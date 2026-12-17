# See LICENSE for licensing information.
#
# Copyright (c) 2016-2024 Regents of the University of California, Santa Cruz
# All rights reserved.
#
import heapq
import numpy
from copy import deepcopy
from openram import debug
from openram.base.vector import vector
from openram.base.vector3d import vector3d
from openram.tech import drc
from .bbox import bbox
from .bbox_node import bbox_node
from .graph_node import graph_node
from .graph_probe import graph_probe
from .graph_utils import snap
from .shape_index import shape_list


class graph:
    """ This is the graph created from the blockages. """

    # Build graphs with `generate_graph_fast` (same graph,
    # much faster). Set to False to use the original per-node method.
    use_fast_graph = True

    def __init__(self, router):

        # This is the graph router that uses this graph
        self.router = router
        self.source_nodes = []
        self.target_nodes = []
        self._blockage_bbox_tree = None
        self._via_bbox_tree = None
        self._nodes = None
        self._lazy = None


    # The bbox trees are only needed by the per-node methods
    # (is_node_blocked, is_probe_blocked, is_via_blocked); the fast graph
    # builder doesn't use them, so they're built on first use.
    @property
    def blockage_bbox_tree(self):
        if self._blockage_bbox_tree is None:
            self.build_bbox_trees()
        return self._blockage_bbox_tree

    @blockage_bbox_tree.setter
    def blockage_bbox_tree(self, tree):
        self._blockage_bbox_tree = tree

    @property
    def via_bbox_tree(self):
        if self._via_bbox_tree is None and len(self.graph_vias):
            self.build_bbox_trees()
        return self._via_bbox_tree

    @via_bbox_tree.setter
    def via_bbox_tree(self, tree):
        self._via_bbox_tree = tree


    def is_routable(self, shape):
        """ Return if a shape is routable in this graph. """

        return shape.name == self.source.name


    def inside_shape(self, point, shape):
        """ Return if the point is inside the shape. """

        # Check if they're on the same layer
        if point.z != self.router.get_zindex(shape.lpp):
            return False
        # Check if the point is inside the shape
        ll, ur = shape.rect
        return shape.on_segment(ll, point, ur)


    def get_safe_pin_values(self, pin):
        """ Get the safe x and y values of the given pin. """

        # Constant values
        pin = pin.get_core()
        offset = self.router.half_wire
        spacing = self.router.track_space
        size_limit = snap(offset * 4 + spacing)

        x_values = []
        y_values = []
        # If one axis size of the pin is greater than the limit, we will take
        # two points at both ends. Otherwise, we will only take the center of
        # this pin.
        if pin.width() > size_limit:
            x_values.append(snap(pin.lx() + offset))
            x_values.append(snap(pin.rx() - offset))
        else:
            x_values.append(snap(pin.cx()))
        if pin.height() > size_limit:
            y_values.append(snap(pin.by() + offset))
            y_values.append(snap(pin.uy() - offset))
        else:
            y_values.append(snap(pin.cy()))

        return x_values, y_values


    def is_probe_blocked(self, p1, p2):
        """
        Return if a probe sent from p1 to p2 encounters a blockage.
        The probe must be sent vertically or horizontally.
        This function assumes that p1 and p2 are on the same layer.
        """

        probe_shape = graph_probe(p1, p2, self.router.get_lpp(p1.z))
        pll, pur = probe_shape.rect
        # Check if any blockage blocks this probe
        for blockage in self.blockage_bbox_tree.iterate_shape(probe_shape):
            bll, bur = blockage.rect
            # Not on the same layer
            if not blockage.same_lpp(blockage.lpp, probe_shape.lpp):
                continue
            # Probe is blocked if the shape isn't routable
            if not self.is_routable(blockage):
                return True
            blockage = blockage.get_core()
            bll, bur = blockage.rect
            # Not overlapping
            if bll.x > pur.x or pll.x > bur.x or bll.y > pur.y or pll.y > bur.y:
                return True
        return False


    def is_node_blocked(self, node):
        """ Return if a node is blocked by a blockage. """

        p = node.center
        x = p.x
        y = p.y
        z = p.z

        def closest(value, checklist):
            """ Return the distance of the closest value in the checklist. """
            diffs = [abs(value - other) for other in checklist]
            return snap(min(diffs))

        wide = self.router.track_wire
        half_wide = self.router.half_wire
        spacing = snap(self.router.track_space + half_wide + drc["grid"])
        blocked = False
        for blockage in self.blockage_bbox_tree.iterate_point(p):
            ll, ur = blockage.rect
            # Not on the same layer
            if self.router.get_zindex(blockage.lpp) != z:
                continue
            # Blocked if not routable
            if not self.is_routable(blockage):
                blocked = True
                continue
            blockage = blockage.get_core()
            ll, ur = blockage.rect
            # Not overlapping
            if ll.x > x or x > ur.x or ll.y > y or y > ur.y:
                blocked = True
                continue
            # Check if the node is too close to one edge of the shape
            lengths = [blockage.width(), blockage.height()]
            centers = blockage.center()
            ll, ur = blockage.rect
            safe = [True, True]
            for i in range(2):
                if lengths[i] >= wide:
                    min_diff = closest(p[i], [ll[i], ur[i]])
                    if min_diff < half_wide:
                        safe[i] = False
                elif centers[i] != p[i]:
                    safe[i] = False
            if not all(safe):
                blocked = True
                continue
            # Check if the node is in a safe region of the shape
            xs, ys = self.get_safe_pin_values(blockage)
            xdiff = closest(p.x, xs)
            ydiff = closest(p.y, ys)
            if xdiff == 0 and ydiff == 0:
                if blockage in [self.source, self.target]:
                    return False
            elif xdiff < spacing and ydiff < spacing:
                blocked = True
        return blocked


    def is_via_blocked(self, nodes):
        """ Return if a via on the given point is blocked by another via. """

        # If the nodes are blocked by a blockage other than a via
        for node in nodes:
            if self.is_node_blocked(node):
                return True

        # Skip if no via is present
        if len(self.graph_vias) == 0:
            return False

        # If the nodes are blocked by a via
        x = node.center.x
        y = node.center.y
        z = node.center.z
        for via in self.via_bbox_tree.iterate_point(node.center):
            ll, ur = via.rect
            # Not overlapping
            if ll.x > x or x > ur.x or ll.y > y or y > ur.y:
                continue
            center = via.center()
            # If not in the center
            if center.x != x or center.y != y:
                return True
        return False


    def create_graph(self, source, target):
        """ Create the graph to run routing on later. """
        debug.info(3, "Creating the graph for source '{}' and target'{}'.".format(source, target))

        # Save source and target information
        self.source = source
        self.target = target

        # Find the region to be routed and only include objects inside that region
        region = deepcopy(source)
        region.bbox([target])
        region = region.inflated_pin(spacing=self.router.track_width + self.router.track_space)
        debug.info(4, "Routing region is {}".format(region.rect))

        # Find the blockages that are in the routing area
        self.graph_blockages = []
        self.find_graph_blockages(region)

        # Find the vias that are in the routing area
        self.graph_vias = []
        self.find_graph_vias(region)

        # Generate the cartesian values from shapes in the area
        x_values, y_values = self.generate_cartesian_values()
        # Adjust the routing region to include "edge" shapes
        region.bbox(self.graph_blockages)
        # Find and include edge shapes to prevent DRC errors
        self.find_graph_blockages(region)
        # Generate the graph nodes from cartesian values. The fast version
        # builds the same graph with numpy rasters instead of bbox-tree
        # queries per node; it returns False (and nothing is changed) when
        # it can't guarantee the same result, e.g. off-grid coordinates.
        if not (graph.use_fast_graph and self.generate_graph_fast(x_values, y_values)):
            # Build the bbox tree
            self.build_bbox_trees()
            self.generate_graph_nodes(x_values, y_values)
            # Save the graph nodes that lie in source and target shapes
            self.save_end_nodes()
        debug.info(4, "Number of blockages detected in the routing region: {}".format(len(self.graph_blockages)))
        debug.info(4, "Number of vias detected in the routing region: {}".format(len(self.graph_vias)))
        debug.info(4, "Number of nodes in the routing graph: {}".format(self.node_count()))


    def find_graph_blockages(self, region):
        """ Find blockages that overlap the routing region. """

        # Keys of the included blockages, for a constant-time duplicate check.
        # Searching self.graph_blockages instead ("blockage in list") compares
        # against every included blockage, and doing that for each blockage of
        # the design made this loop quadratic in the number of blockages.
        included = {self.blockage_key(blockage) for blockage in self.graph_blockages}
        blockages = self.router.blockages
        if isinstance(blockages, shape_list):
            # Only the blockages near the region (list order kept); the
            # index applies the same inclusive overlap test as overlaps()
            (rll, rur) = region.rect
            blockages = blockages.query(rll.x, rll.y, rur.x, rur.y)
        for blockage in blockages:
            # Skip if already included
            key = self.blockage_key(blockage)
            if key in included:
                continue
            # Set the region's lpp to current blockage's lpp so that the
            # overlaps method works
            region.lpp = blockage.lpp
            if region.overlaps(blockage):
                self.graph_blockages.append(blockage)
                included.add(key)
        # Make sure that the source or target fake pins are included as blockage
        # (only cores with the same layer and rectangle can be equal)
        cores = {}
        for blockage in self.graph_blockages:
            core = blockage.get_core()
            (ll, ur) = core.rect
            cores.setdefault((core.lpp, ll.x, ll.y, ur.x, ur.y), []).append(core)
        for shape in [self.source, self.target]:
            (ll, ur) = shape.rect
            for blockage in cores.get((shape.lpp, ll.x, ll.y, ur.x, ur.y), []):
                if shape == blockage:
                    break
            else:
                self.graph_blockages.append(shape)
                core = shape.get_core()
                (ll, ur) = core.rect
                cores.setdefault((core.lpp, ll.x, ll.y, ur.x, ur.y), []).append(core)


    @staticmethod
    def blockage_key(shape):
        """
        Key under which two shapes are equal exactly when pin_layout.__eq__
        says so: same class (__eq__ is False between a class and its
        subclass), same lpp and same rectangle. The coordinates are compared
        as numbers, not via the cached hash, which is taken from repr() and
        tells 1 and 1.0 apart although they are equal.
        """
        (ll, ur) = shape.rect
        return (type(shape), shape.lpp, ll.x, ll.y, ur.x, ur.y)


    def find_graph_vias(self, region):
        """ Find vias that overlap the routing region. """

        vias = self.router.vias
        if isinstance(vias, shape_list):
            (rll, rur) = region.rect
            vias = vias.query(rll.x, rll.y, rur.x, rur.y)
        included = set()
        for via in vias:
            # Skip if already included (an equal via is in the list; the
            # vias are all graph_shapes, so equal means equal key)
            key = self.blockage_key(via)
            if key in included:
                continue
            # Set the regions's lpp to current via's lpp so that the
            # overlaps method works
            region.lpp = via.lpp
            if region.overlaps(via):
                self.graph_vias.append(via)
                included.add(key)


    def build_bbox_trees(self):
        """ Build bbox trees for blockages and vias in the routing region. """

        # Bbox tree for blockages
        self.blockage_bbox_tree = bbox_node(bbox(self.graph_blockages[0]))
        for i in range(1, len(self.graph_blockages)):
            self.blockage_bbox_tree.insert(bbox(self.graph_blockages[i]))
        # Bbox tree for vias
        if len(self.graph_vias) == 0:
            return
        self.via_bbox_tree = bbox_node(bbox(self.graph_vias[0]))
        for i in range(1, len(self.graph_vias)):
            self.via_bbox_tree.insert(bbox(self.graph_vias[i]))


    def generate_cartesian_values(self):
        """
        Generate x and y values from all the corners of the shapes in the
        routing region.
        """

        x_values = set()
        y_values = set()

        # Add inner values for blockages of the routed type
        for shape in self.graph_blockages:
            if not self.is_routable(shape):
                continue
            # Get the safe pin values
            xs, ys = self.get_safe_pin_values(shape)
            x_values.update(xs)
            y_values.update(ys)

        # Add corners for blockages
        offset = vector([drc["grid"]] * 2)
        for blockage in self.graph_blockages:
            ll, ur = blockage.rect
            # Add minimum offset to the blockage corner nodes to prevent overlap
            nll = snap(ll - offset)
            nur = snap(ur + offset)
            x_values.update([nll.x, nur.x])
            y_values.update([nll.y, nur.y])

        # Add center values for existing vias
        for via in self.graph_vias:
            p = via.center()
            x_values.add(p.x)
            y_values.add(p.y)

        # Sort x and y values
        x_values = list(x_values)
        y_values = list(y_values)
        x_values.sort()
        y_values.sort()

        return x_values, y_values


    def generate_graph_nodes(self, x_values, y_values):
        """
        Generate all graph nodes using the cartesian values and connect the
        orthogonal neighbors.
        """

        # Generate all nodes
        self.nodes = []
        for x in x_values:
            for y in y_values:
                for z in [0, 1]:
                    self.nodes.append(graph_node([x, y, z]))

        # Mark nodes that will be removed
        self.mark_blocked_nodes()

        # Connect closest nodes that won't be removed
        def search(index, condition, shift):
            """ Search and connect neighbor nodes. """
            base_nodes = self.nodes[index:index+2]
            found = [base_nodes[0].remove,
                     base_nodes[1].remove]
            while condition(index) and not all(found):
                nodes = self.nodes[index - shift:index - shift + 2]
                for k in range(2):
                    if not found[k] and not nodes[k].remove:
                        found[k] = True
                        if not self.is_probe_blocked(base_nodes[k].center, nodes[k].center):
                            base_nodes[k].add_neighbor(nodes[k])
                index -= shift
        y_len = len(y_values)
        for i in range(0, len(self.nodes), 2):
            search(i, lambda count: (count / 2) % y_len, 2) # Down
            search(i, lambda count: (count / 2) >= y_len, y_len * 2) # Left
            if not self.nodes[i].remove and \
               not self.nodes[i + 1].remove and \
               not self.is_via_blocked(self.nodes[i:i+2]):
                self.nodes[i].add_neighbor(self.nodes[i + 1])

        # Remove marked nodes
        self.remove_blocked_nodes()


    def generate_graph_fast(self, x_values, y_values):
        """
        Build the same graph as `build_bbox_trees` + `generate_graph_nodes` +
        `save_end_nodes`, but with numpy rasters over the Hanan grid instead
        of a bbox-tree query per node and per probe:

        - node blocked: as `is_node_blocked` (any non-routable blockage on
          the node's layer contains it, or a routable one rejects it, unless
          the node is a safe point of the source or target);
        - probe blocked: as `is_probe_blocked`; a probe between two grid
          points overlaps a rectangle exactly when one of the unit grid
          segments it is made of does, so non-routable blockages are
          rasterized onto unit segments; probes that touch a routable
          blockage are checked exactly;
        - via blocked: as `is_via_blocked`;
        - nodes are created only if not blocked, in the same order (so A*
          breaks ties the same way), and each node's neighbor list is in the
          order `generate_graph_nodes` builds it: down, left, via, up, right.

        Values that need `snap()` arithmetic are compared as integers in grid
        units. Returns False, without changing anything, if a coordinate is
        not on that grid (the caller then uses the original method).
        """
        r = self.router
        nx = len(x_values)
        ny = len(y_values)
        X = numpy.array(x_values, dtype=float)
        Y = numpy.array(y_values, dtype=float)

        # Integer grid units for the comparisons done after snap()
        decimals = len(str(drc["grid"]).split('.')[1])
        scale = 10 ** decimals

        def to_int(values):
            a = numpy.asarray(values, dtype=float) * scale
            ai = numpy.rint(a)
            if not numpy.all(numpy.abs(a - ai) < 1e-6):
                return None
            return ai.astype(numpy.int64)

        XI = to_int(X)
        YI = to_int(Y)
        if XI is None or YI is None:
            return False

        wide = r.track_wire
        half_wide = r.half_wire
        spacing = snap(r.track_space + half_wide + drc["grid"])
        consts = to_int([half_wide, spacing])
        if consts is None:
            return False
        ihalf, ispacing = int(consts[0]), int(consts[1])
        lpps = [r.get_lpp(0), r.get_lpp(1)]

        # Node rasters [z, i, j]
        hard = numpy.zeros((2, nx, ny), dtype=bool)
        soft = numpy.zeros((2, nx, ny), dtype=bool)
        keep = numpy.zeros((2, nx, ny), dtype=bool)
        # Unit segment rasters: vertical vseg[z, i, j] = (x_i, y_j)-(x_i, y_j+1),
        # horizontal hseg[z, i, j] = (x_i, y_j)-(x_i+1, y_j)
        vseg = numpy.zeros((2, nx, max(ny - 1, 0)), dtype=bool)
        hseg = numpy.zeros((2, max(nx - 1, 0), ny), dtype=bool)
        vseg_r = numpy.zeros_like(vseg)
        hseg_r = numpy.zeros_like(hseg)
        # Routable blockages per probe layer: inflated rect and core rect
        probe_routable = [[], []]

        node_work = []
        blockages = self.graph_blockages
        rects = [blockage.rect for blockage in blockages]
        I0 = numpy.searchsorted(X, [ll.x for (ll, ur) in rects], "left").tolist()
        I1 = numpy.searchsorted(X, [ur.x for (ll, ur) in rects], "right").tolist()
        J0 = numpy.searchsorted(Y, [ll.y for (ll, ur) in rects], "left").tolist()
        J1 = numpy.searchsorted(Y, [ur.y for (ll, ur) in rects], "right").tolist()
        # Layer of a blockage for nodes (zindex) and for probes (same_lpp)
        layer_info = {}
        for k, blockage in enumerate(blockages):
            (ll, ur) = rects[k]
            i0 = I0[k]
            i1 = I1[k]
            j0 = J0[k]
            j1 = J1[k]
            routable = self.is_routable(blockage)
            info = layer_info.get(blockage.lpp)
            if info is None:
                info = (r.get_zindex(blockage.lpp),
                        [pz for pz in (0, 1) if blockage.same_lpp(blockage.lpp, lpps[pz])])
                layer_info[blockage.lpp] = info
            (z, probe_layers) = info
            # Nodes (layer by zindex, as is_node_blocked)
            if i0 < i1 and j0 < j1:
                if routable:
                    node_work.append((blockage, z, i0, i1, j0, j1))
                else:
                    hard[z, i0:i1, j0:j1] = True
            # Probes (layer by same_lpp, as is_probe_blocked)
            sj0 = max(j0 - 1, 0)
            sj1 = min(j1, ny - 1)
            si0 = max(i0 - 1, 0)
            si1 = min(i1, nx - 1)
            for pz in probe_layers:
                vs = vseg_r if routable else vseg
                hs = hseg_r if routable else hseg
                if i0 < i1 and sj0 < sj1:
                    vs[pz, i0:i1, sj0:sj1] = True
                if si0 < si1 and j0 < j1:
                    hs[pz, si0:si1, j0:j1] = True
                if routable:
                    (cll, cur) = blockage.get_core().rect
                    probe_routable[pz].append((ll.x, ll.y, ur.x, ur.y,
                                               cll.x, cll.y, cur.x, cur.y))

        # Routable blockages: the checks of is_node_blocked, in grid units
        for (blockage, z, i0, i1, j0, j1) in node_work:
            core = blockage.get_core()
            (cll, cur) = core.rect
            xs = X[i0:i1]
            ys = Y[j0:j1]
            xi = XI[i0:i1]
            yi = YI[j0:j1]
            inside_x = (cll.x <= xs) & (xs <= cur.x)
            inside_y = (cll.y <= ys) & (ys <= cur.y)
            lengths = [core.width(), core.height()]
            centers = core.center()
            vals = to_int([cll.x, cur.x, cll.y, cur.y, centers.x, centers.y])
            xsafe, ysafe = self.get_safe_pin_values(core)
            sx = to_int(xsafe)
            sy = to_int(ysafe)
            if vals is None or sx is None or sy is None:
                return False
            if lengths[0] >= wide:
                safe_x = numpy.minimum(numpy.abs(xi - vals[0]), numpy.abs(xi - vals[1])) >= ihalf
            else:
                safe_x = xi == vals[4]
            if lengths[1] >= wide:
                safe_y = numpy.minimum(numpy.abs(yi - vals[2]), numpy.abs(yi - vals[3])) >= ihalf
            else:
                safe_y = yi == vals[5]
            xdiff = numpy.abs(xi[:, None] - sx[None, :]).min(axis=1)
            ydiff = numpy.abs(yi[:, None] - sy[None, :]).min(axis=1)
            inside = inside_x[:, None] & inside_y[None, :]
            safe = inside & (safe_x[:, None] & safe_y[None, :])
            exact = (xdiff == 0)[:, None] & (ydiff == 0)[None, :]
            near = (xdiff < ispacing)[:, None] & (ydiff < ispacing)[None, :]
            blocks = ~safe | (~exact & near)
            soft[z, i0:i1, j0:j1] |= blocks
            if core in [self.source, self.target]:
                keep[z, i0:i1, j0:j1] |= safe & exact

        removed = (hard | soft) & ~keep
        alive = ~removed

        # Via blocked (checked on the upper node's point, as is_via_blocked)
        via_bad = numpy.zeros((nx, ny), dtype=bool)
        if len(self.graph_vias):
            count = numpy.zeros((nx, ny), dtype=numpy.int64)
            for via in self.graph_vias:
                (ll, ur) = via.rect
                i0 = int(numpy.searchsorted(X, ll.x, "left"))
                i1 = int(numpy.searchsorted(X, ur.x, "right"))
                j0 = int(numpy.searchsorted(Y, ll.y, "left"))
                j1 = int(numpy.searchsorted(Y, ur.y, "right"))
                if i0 >= i1 or j0 >= j1:
                    continue
                count[i0:i1, j0:j1] += 1
                c = via.center()
                ci = int(numpy.searchsorted(X, c.x, "left"))
                cj = int(numpy.searchsorted(Y, c.y, "left"))
                if i0 <= ci < i1 and j0 <= cj < j1 and X[ci] == c.x and Y[cj] == c.y:
                    count[ci, cj] -= 1
            via_bad = count > 0

        # Edges. Flat node index: (i * ny + j) * 2 + z (creation order)
        total = nx * ny * 2
        down = numpy.full(total, -1, dtype=numpy.int64)
        up = numpy.full(total, -1, dtype=numpy.int64)
        left = numpy.full(total, -1, dtype=numpy.int64)
        right = numpy.full(total, -1, dtype=numpy.int64)
        via = numpy.full(total, -1, dtype=numpy.int64)
        for z in (0, 1):
            # Vertical neighbors: consecutive alive nodes in a column
            vcs = numpy.zeros((nx, ny), dtype=numpy.int64)
            if ny > 1:
                numpy.cumsum(vseg[z], axis=1, out=vcs[:, 1:])
            vcs_r = numpy.zeros((nx, ny), dtype=numpy.int64)
            if ny > 1:
                numpy.cumsum(vseg_r[z], axis=1, out=vcs_r[:, 1:])
            I, J = numpy.nonzero(alive[z])
            if len(I) > 1:
                same = I[1:] == I[:-1]
                ia = I[:-1][same]
                ja = J[:-1][same]
                jb = J[1:][same]
                blocked = (vcs[ia, jb] - vcs[ia, ja]) > 0
                check = ~blocked & ((vcs_r[ia, jb] - vcs_r[ia, ja]) > 0)
                if check.any():
                    idx = numpy.nonzero(check)[0]
                    blocked[idx] = self.routable_probes_blocked(probe_routable[z], X[ia[idx]], Y[ja[idx]], X[ia[idx]], Y[jb[idx]])
                ok = ~blocked
                lo = (ia[ok] * ny + ja[ok]) * 2 + z
                hi = (ia[ok] * ny + jb[ok]) * 2 + z
                down[hi] = lo
                up[lo] = hi
            # Horizontal neighbors: consecutive alive nodes in a row
            hcs = numpy.zeros((nx, ny), dtype=numpy.int64)
            if nx > 1:
                numpy.cumsum(hseg[z], axis=0, out=hcs[1:, :])
            hcs_r = numpy.zeros((nx, ny), dtype=numpy.int64)
            if nx > 1:
                numpy.cumsum(hseg_r[z], axis=0, out=hcs_r[1:, :])
            J, I = numpy.nonzero(alive[z].T)
            if len(J) > 1:
                same = J[1:] == J[:-1]
                jj = J[:-1][same]
                ia = I[:-1][same]
                ib = I[1:][same]
                blocked = (hcs[ib, jj] - hcs[ia, jj]) > 0
                check = ~blocked & ((hcs_r[ib, jj] - hcs_r[ia, jj]) > 0)
                if check.any():
                    idx = numpy.nonzero(check)[0]
                    blocked[idx] = self.routable_probes_blocked(probe_routable[z], X[ia[idx]], Y[jj[idx]], X[ib[idx]], Y[jj[idx]])
                ok = ~blocked
                lo = (ia[ok] * ny + jj[ok]) * 2 + z
                hi = (ib[ok] * ny + jj[ok]) * 2 + z
                left[hi] = lo
                right[lo] = hi
        # Vias between the two layers
        I, J = numpy.nonzero(alive[0] & alive[1] & ~via_bad)
        base = (I * ny + J) * 2
        via[base] = base + 1
        via[base + 1] = base

        # Nodes in creation order. They are created lazily (see `lazy_node`):
        # a graph has far more nodes than A* visits. Ids are reserved now,
        # in creation order, so they compare exactly as eager ones would.
        flat_alive = numpy.nonzero(alive.transpose(1, 2, 0).reshape(-1))[0]
        count = len(flat_alive)
        rank_of = numpy.full(total + 1, -1, dtype=numpy.int64)
        rank_of[flat_alive] = numpy.arange(count)
        links = numpy.stack([down, left, via, up, right], axis=1)[flat_alive]
        # -1 (no neighbor) maps to rank_of[-1] == -1
        links = rank_of[links].tolist()
        ij = flat_alive >> 1
        self._lazy = {
            "base": graph_node.next_id,
            "x": [x_values[i] for i in (ij // ny).tolist()],
            "y": [y_values[j] for j in (ij % ny).tolist()],
            "z": (flat_alive & 1).tolist(),
            "links": links,
            "cache": {},
        }
        graph_node.next_id += count
        self._nodes = None

        # Source and target nodes (as save_end_nodes)
        def inside_mask(shape):
            mask = numpy.zeros((nx, ny, 2), dtype=bool)
            (ll, ur) = shape.rect
            z = r.get_zindex(shape.lpp)
            mx = (X <= max(ll.x, ur.x)) & (X >= min(ll.x, ur.x))
            my = (Y <= max(ll.y, ur.y)) & (Y >= min(ll.y, ur.y))
            mask[:, :, z] = mx[:, None] & my[None, :]
            return mask.reshape(-1)[flat_alive]
        in_source = inside_mask(self.source)
        in_target = inside_mask(self.target) & ~in_source
        self._source_ranks = numpy.nonzero(in_source)[0].tolist()
        self._target_ranks = numpy.nonzero(in_target)[0].tolist()
        self.source_nodes.extend(self.get_lazy_node(k) for k in self._source_ranks)
        self.target_nodes.extend(self.get_lazy_node(k) for k in self._target_ranks)
        return True


    def get_lazy_node(self, rank):
        """ Return the node with the given rank of a lazily built graph. """
        lazy = self._lazy
        cache = lazy["cache"]
        node = cache.get(rank)
        if node is None:
            node = lazy_node.__new__(lazy_node)
            node.id = lazy["base"] + rank
            node.center = vector3d(lazy["x"][rank], lazy["y"][rank], lazy["z"][rank])
            node.remove = False
            node._graph = self
            node._rank = rank
            node._neighbors = None
            cache[rank] = node
        return node


    def node_count(self):
        """ Return the number of nodes without creating lazy ones. """
        if self._nodes is None and self._lazy is not None:
            return len(self._lazy["z"])
        return len(self.nodes)


    @property
    def nodes(self):
        if self._nodes is None and self._lazy is not None:
            self._nodes = [self.get_lazy_node(k) for k in range(len(self._lazy["z"]))]
        return self._nodes

    @nodes.setter
    def nodes(self, nodes):
        self._nodes = nodes
        self._lazy = None


    @staticmethod
    def routable_probes_blocked(rects, x0, y0, x1, y1):
        """
        For probes from (x0, y0) to (x1, y1) (arrays, x0 <= x1, y0 <= y1),
        return whether a routable blockage blocks them as in
        `is_probe_blocked`: its rect overlaps the probe but its core doesn't.
        """
        rects = numpy.array(rects, dtype=float).reshape(-1, 8)
        result = numpy.zeros(len(x0), dtype=bool)
        step = max(1, 2000000 // max(len(rects), 1))
        for s in range(0, len(x0), step):
            px0 = x0[s:s + step, None]
            py0 = y0[s:s + step, None]
            px1 = x1[s:s + step, None]
            py1 = y1[s:s + step, None]
            hit = (rects[:, 0] <= px1) & (px0 <= rects[:, 2]) & (rects[:, 1] <= py1) & (py0 <= rects[:, 3])
            core = (rects[:, 4] <= px1) & (px0 <= rects[:, 6]) & (rects[:, 5] <= py1) & (py0 <= rects[:, 7])
            result[s:s + step] = (hit & ~core).any(axis=1)
        return result


    def mark_blocked_nodes(self):
        """ Mark graph nodes to be removed that are blocked by a blockage. """

        for i in range(len(self.nodes) - 1, -1, -1):
            node = self.nodes[i]
            if self.is_node_blocked(node):
                node.remove = True


    def remove_blocked_nodes(self):
        """ Remove graph nodes that are marked to be removed. """

        for i in range(len(self.nodes) - 1, -1, -1):
            node = self.nodes[i]
            if node.remove:
                node.remove_all_neighbors()
        # Filter in one pass: calling list.remove() for every marked node
        # searches the list each time, which is quadratic in the number of
        # nodes and takes hours for large routing graphs. Nodes compare by
        # identity, so the resulting list is the same.
        self.nodes = [node for node in self.nodes if not node.remove]


    def save_end_nodes(self):
        """ Save graph nodes that are inside source and target pins. """

        for node in self.nodes:
            if self.inside_shape(node.center, self.source):
                self.source_nodes.append(node)
            elif self.inside_shape(node.center, self.target):
                self.target_nodes.append(node)


    def find_shortest_path(self):
        """
        Find the shortest path from the source node to target node using the
        A* algorithm.
        """

        if self._lazy is not None and self._nodes is None:
            return self.find_shortest_path_lazy()

        # Heuristic function to calculate the scores: the distance to the closest
        # target, over all targets at once with numpy (the same float operations
        # as a loop, so the same values). It is cached: a node can be pushed to the
        # queue many times.
        tx = numpy.array([t.center.x for t in self.target_nodes], dtype=float)
        ty = numpy.array([t.center.y for t in self.target_nodes], dtype=float)
        tz = numpy.array([t.center.z for t in self.target_nodes], dtype=float)
        h_cache = {}
        def h(node):
            """ Return the estimated distance to the closest target. """
            if node.id in h_cache:
                return h_cache[node.id]
            min_dist = float("inf")
            if len(tx):
                c = node.center
                min_dist = float((numpy.abs(tx - c.x) + numpy.abs(ty - c.y) + numpy.abs(tz - c.z)).min())
            h_cache[node.id] = min_dist
            return min_dist

        # Target check by node id: searching the target node list for every
        # visited node is slow for large targets (nodes compare by identity)
        target_ids = {node.id for node in self.target_nodes}

        # Initialize data structures to be used for A* search
        queue = []
        close_set = set()
        came_from = {}
        g_scores = {}
        f_scores = {}

        # Initialize score values for the source nodes
        for node in self.source_nodes:
            g_scores[node.id] = 0
            f_scores[node.id] = h(node)
            heapq.heappush(queue, (f_scores[node.id], node.id, node))

        # Run the A* algorithm
        while len(queue) > 0:
            # Get the closest node from the queue
            current = heapq.heappop(queue)[2]

            # Skip this node if already discovered
            if current in close_set:
                continue
            close_set.add(current)

            # Check if we've reached the target
            if current.id in target_ids:
                path = []
                while current.id in came_from:
                    path.append(current)
                    current = came_from[current.id]
                path.append(current)
                path.reverse()
                return path

            # Get the previous node to better calculate the next costs
            prev_node = None
            if current.id in came_from:
                prev_node = came_from[current.id]

            # Update neighbor scores
            for node in current.neighbors:
                tentative_score = current.get_edge_cost(node, prev_node) + g_scores[current.id]
                if node.id not in g_scores or tentative_score < g_scores[node.id]:
                    came_from[node.id] = current
                    g_scores[node.id] = tentative_score
                    f_scores[node.id] = tentative_score + h(node)
                    heapq.heappush(queue, (f_scores[node.id], node.id, node))

        # Return None if not connected
        return None


def _find_shortest_path_lazy(self):
    """
    `find_shortest_path` on a lazily built graph, working on node ranks and
    plain lists instead of node objects. It does the same float operations
    in the same order (edge costs of `graph_node.get_edge_cost`, the numpy
    heuristic, heap keys (f, id)), so it visits the nodes in the same order
    and returns the same path, as node objects.
    """
    lazy = self._lazy
    xs = lazy["x"]
    ys = lazy["y"]
    zs = lazy["z"]
    links = lazy["links"]
    base = lazy["base"]
    grid = drc["grid"]

    tx = numpy.array([xs[k] for k in self._target_ranks], dtype=float)
    ty = numpy.array([ys[k] for k in self._target_ranks], dtype=float)
    tz = numpy.array([zs[k] for k in self._target_ranks], dtype=float)
    h_cache = {}
    has_targets = len(tx) > 0

    def h(k):
        """ Return the estimated distance to the closest target. """
        value = h_cache.get(k)
        if value is None:
            value = float("inf")
            if has_targets:
                value = float((numpy.abs(tx - xs[k]) + numpy.abs(ty - ys[k]) + numpy.abs(tz - zs[k])).min())
            h_cache[k] = value
        return value

    target_set = set(self._target_ranks)
    queue = []
    close_set = set()
    came_from = {}
    g_scores = {}

    for k in self._source_ranks:
        g_scores[k] = 0
        heapq.heappush(queue, (h(k), base + k, k))

    while queue:
        current = heapq.heappop(queue)[2]
        if current in close_set:
            continue
        close_set.add(current)

        if current in target_set:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(current)
            path.reverse()
            return [self.get_lazy_node(k) for k in path]

        cx = xs[current]
        cy = ys[current]
        cz = zs[current]
        prev = came_from.get(current)
        if prev is not None:
            prev_dir = (cx == xs[prev], cy == ys[prev])
        g_current = g_scores[current]
        for k in links[current]:
            if k < 0:
                continue
            ox = xs[k]
            oy = ys[k]
            # graph_node.get_edge_cost
            is_vertical = cx == ox
            layer_dist = abs(cx - ox) + abs(cy - oy)
            if is_vertical != bool(cz):
                layer_dist *= 4
            if prev is not None and prev_dir != (cx == ox, cy == oy):
                layer_dist += grid
            via_dist = abs(cz - zs[k]) * 2
            tentative_score = layer_dist + via_dist + g_current
            if k not in g_scores or tentative_score < g_scores[k]:
                came_from[k] = current
                g_scores[k] = tentative_score
                heapq.heappush(queue, (tentative_score + h(k), base + k, k))

    return None


graph.find_shortest_path_lazy = _find_shortest_path_lazy


class lazy_node(graph_node):
    """
    A graph node of a graph built by `generate_graph_fast`, created on first
    use. Its neighbor list is built on first access, in the same order as
    `generate_graph_nodes` would have built it.
    """

    @property
    def neighbors(self):
        if self._neighbors is None:
            graph = self._graph
            self._neighbors = [graph.get_lazy_node(k)
                               for k in graph._lazy["links"][self._rank] if k >= 0]
        return self._neighbors

    @neighbors.setter
    def neighbors(self, neighbors):
        self._neighbors = neighbors
