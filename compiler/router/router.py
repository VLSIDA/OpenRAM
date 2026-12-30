# See LICENSE for licensing information.
#
# Copyright (c) 2016-2024 Regents of the University of California, Santa Cruz
# All rights reserved.
#
from openram import debug
from openram.base.vector import vector
from openram.gdsMill import gdsMill
from openram.tech import GDS
from openram.tech import drc
from openram.tech import layer as tech_layer
from openram import OPTS
from .graph_shape import graph_shape
from .graph_utils import snap
from .router_tech import router_tech
from .shape_index import shape_list
_shape_list_type = shape_list


class router(router_tech):
    """
    This is the base class for routers that use the Hanan grid graph method.
    """

    def __init__(self, layers, design, bbox=None):

        # `router_tech` contains tech constants for the router
        router_tech.__init__(self, layers, route_track_width=1)

        # Layers that can be used for routing
        self.layers = layers
        # This is the `hierarchy_layout` object
        self.design = design
        # Temporary GDSII file name to find pins and blockages
        self.gds_filename = OPTS.openram_temp + "temp.gds"
        # Calculate the bounding box for routing around the perimeter
        # FIXME: We wouldn't do this if `rom_bank` wasn't behaving weird
        if bbox is None:
            self.bbox = self.design.get_bbox(margin=11 * self.track_width)
        else:
            ll, ur = bbox
            margin = vector([11 * self.track_width] * 2)
            self.bbox = [ll - margin, ur + margin]
        # Dictionary for vdd and gnd pins
        self.pins = {}
        # Set of all the pins
        self.all_pins = set()
        # This is all the blockages including the pins. The graph class handles
        # pins as blockages while considering their routability
        self.blockages = []
        # This is all the vias between routing layers
        self.vias = []
        # Fake pins are imaginary pins on the side supply pins to route other
        # pins to them
        self.fake_pins = []

        # Set the offset here
        self.half_wire = snap(self.track_wire / 2)
        # Cached spatial index of `all_pins` (see `get_pin_index`)
        self._pin_index = None
        self._pin_index_ids = None


    # `blockages` and `vias` are `shape_list`s: ordered like the plain lists
    # they replace, plus a spatial index for overlap queries. Assigning a
    # plain list wraps it.
    @property
    def blockages(self):
        return self._blockages

    @blockages.setter
    def blockages(self, shapes):
        self._blockages = shapes if isinstance(shapes, shape_list) else shape_list(shapes)

    @property
    def vias(self):
        return self._vias

    @vias.setter
    def vias(self, shapes):
        self._vias = shapes if isinstance(shapes, shape_list) else shape_list(shapes)


    def get_pin_index(self):
        """
        Return `(index, order)` for `all_pins`: a `shape_list` of the pins and
        each pin's position in the set's iteration order (by id). Rebuilt
        whenever the set's members change.
        """
        ids = frozenset(map(id, self.all_pins))
        if self._pin_index is None or ids != self._pin_index_ids:
            pins = list(self.all_pins)
            self._pin_index = shape_list(pins)
            self._pin_index_order = {id(pin): i for i, pin in enumerate(pins)}
            self._pin_index_ids = ids
        return self._pin_index, self._pin_index_order


    def prepare_gds_reader(self):
        """ Write the current layout to a temporary file to read the layout. """

        # NOTE: Avoid using this function if possible since it is too slow to
        # write/read these files
        self.design.gds_write(self.gds_filename)
        self.layout = gdsMill.VlsiLayout(units=GDS["unit"])
        self.reader = gdsMill.Gds2reader(self.layout)
        self.reader.loadFromFile(self.gds_filename)


    def merge_shapes(self, merger, shape_list):
        """
        Merge shapes in the list into the merger if they are contained or
        aligned by the merger.
        """

        if isinstance(shape_list, _shape_list_type):
            self.merge_shapes_indexed(merger, shape_list)
            return
        merger_core = merger.get_core()
        for shape in list(shape_list):
            shape_core = shape.get_core()
            # If merger contains the shape, remove it from the list
            if merger_core.contains(shape_core):
                shape_list.remove(shape)
            # If the merger aligns with the shape, expand the merger and remove
            # the shape from the list
            elif merger_core.aligns(shape_core):
                merger.bbox([shape])
                merger_core.bbox([shape_core])
                shape_list.remove(shape)


    def merge_shapes_indexed(self, merger, shapes):
        """
        `merge_shapes` for a `shape_list`, with the same result: the shapes
        are visited in list order against the growing merger, and each match
        removes the first equal shape from the list (`list.remove`). Only the
        shapes whose rect may overlap the merger's core are visited; the
        others can neither be contained by it nor align with it.
        """
        import heapq
        merger_core = merger.get_core()
        # Shapes of the list at the start, by seq (the snapshot of the loop)
        end = shapes._next
        removed = {}    # seq -> shape removed from the list during this merge
        seen = set()
        heap = []

        def collect(after):
            (ll, ur) = merger_core.rect
            for seq in shapes.query_seqs(ll.x, ll.y, ur.x, ur.y):
                if after < seq < end and seq not in seen:
                    seen.add(seq)
                    heapq.heappush(heap, seq)
            for seq in removed:
                if after < seq < end and seq not in seen:
                    seen.add(seq)
                    heapq.heappush(heap, seq)

        collect(-1)
        while heap:
            seq = heapq.heappop(heap)
            shape = shapes.get(seq)
            if shape is None:
                shape = removed[seq]
            shape_core = shape.get_core()
            if merger_core.contains(shape_core):
                first = shapes.first_equal(shape)
                removed[first] = shapes._drop(first)
            elif merger_core.aligns(shape_core):
                merger.bbox([shape])
                merger_core.bbox([shape_core])
                first = shapes.first_equal(shape)
                removed[first] = shapes._drop(first)
                # The merger grew: shapes later in the list may match now
                collect(seq)


    def core_contained_by_indexed(self, shape, shapes):
        """
        `shape.core_contained_by_any(shapes)` for a `shape_list` whose
        members' cores lie inside their rects.
        """
        core = shape.get_core()
        (ll, ur) = core.rect
        for other in shapes.query(ll.x, ll.y, ur.x, ur.y):
            if other.get_core().contains(core):
                return True
        return False


    def find_pins(self, pin_name):
        """ Find the pins with the given name. """
        debug.info(4, "Finding all pins for {}".format(pin_name))

        shape_list = self.layout.getAllPinShapes(str(pin_name))
        pin_set = set()
        for shape in shape_list:
            layer, boundary = shape
            # gdsMill boundaries are in (left, bottom, right, top) order
            ll = vector(boundary[0], boundary[1])
            ur = vector(boundary[2], boundary[3])
            rect = [ll, ur]
            new_pin = graph_shape(pin_name, rect, layer)
            # Skip this pin if it's contained by another pin of the same type
            if new_pin.core_contained_by_any(pin_set):
                continue
            # Merge previous pins into this one if possible
            self.merge_shapes(new_pin, pin_set)
            pin_set.add(new_pin)
        # Add these pins to the 'pins' dict
        self.pins[pin_name] = pin_set
        self.all_pins.update(pin_set)


    def find_blockages(self, name="blockage", shape_list=None):
        """ Find all blockages in the routing layers. """
        debug.info(4, "Finding blockages...")

        for lpp in [self.vert_lpp, self.horiz_lpp]:
            # If the list of shapes is given, don't get them from gdsMill
            if shape_list is None:
                shapes = self.layout.getAllShapes(lpp)
            else:
                shapes = shape_list
            for boundary in shapes:
                if shape_list is not None:
                    if boundary.lpp != lpp:
                        continue
                    ll = boundary.ll()
                    ur = boundary.ur()
                else:
                    # gdsMill boundaries are in (left, bottom, right, top) order
                    ll = vector(boundary[0], boundary[1])
                    ur = vector(boundary[2], boundary[3])
                rect = [ll, ur]
                new_shape = graph_shape(name, rect, lpp)
                new_shape = self.inflate_shape(new_shape)
                # Skip this blockage if it's contained by a pin or an existing
                # blockage
                if self.core_contained_by_indexed(new_shape, self.get_pin_index()[0]) or \
                   self.core_contained_by_indexed(new_shape, self.blockages):
                    continue
                # Merge previous blockages into this one if possible
                self.merge_shapes(new_shape, self.blockages)
                self.blockages.append(new_shape)


    def find_vias(self, shape_list=None):
        """ Find all vias in the routing layers. """
        debug.info(4, "Finding vias...")

        # Prepare lpp values here
        from openram.tech import layer
        via_lpp = layer[self.via_layer_name]
        valid_lpp = self.horiz_lpp # Just a temporary lpp to prevent errors

        # If the list of shapes is given, don't get them from gdsMill
        if shape_list is None:
            shapes = self.layout.getAllShapes(via_lpp)
        else:
            shapes = shape_list
        for boundary in shapes:
            if shape_list is not None:
                ll = boundary.ll()
                ur = boundary.ur()
            else:
                # gdsMill boundaries are in (left, bottom, right, top) order
                ll = vector(boundary[0], boundary[1])
                ur = vector(boundary[2], boundary[3])
            rect = [ll, ur]
            new_shape = graph_shape("via", rect, valid_lpp)
            # Skip this via if it's contained by an existing via blockage
            (sll, sur) = new_shape.rect
            if any(via.contains(new_shape)
                   for via in self.vias.query(sll.x, sll.y, sur.x, sur.y)):
                continue
            self.vias.append(self.inflate_shape(new_shape))


    def convert_vias(self):
        """ Convert vias that overlap a pin. """

        # Same result as checking every pin in `all_pins` order for every via:
        # only the pins whose rect overlaps the via core can match, and the
        # first of those in set order wins.
        pin_index, pin_order = self.get_pin_index()
        last_pin = None
        for pin in self.all_pins:
            last_pin = pin
        for via in self.vias:
            via_core = via.get_core()
            (ll, ur) = via_core.rect
            match = None
            for pin in pin_index.query(ll.x, ll.y, ur.x, ur.y):
                if match is not None and pin_order[id(pin)] > pin_order[id(match)]:
                    continue
                pin_core = pin.get_core()
                via_core.lpp = pin_core.lpp
                if via_core.overlaps(pin_core):
                    match = pin
            if match is not None:
                # The original loop leaves the core on the matching pin's lpp
                via_core.lpp = match.get_core().lpp
                via.rename(match.name)
            elif last_pin is not None:
                via_core.lpp = last_pin.get_core().lpp


    def convert_blockages(self):
        """ Convert blockages that overlap a pin. """

        # NOTE: You need to run `convert_vias()` before since a blockage may
        # be connected to a pin through a via.
        # Same result as the loops over all pins (in set order) and all vias
        # (in list order) for each blockage; only the shapes near the blockage
        # are checked.
        pin_index, pin_order = self.get_pin_index()
        pin_vias = shape_list(via for via in self.vias if via.name != "via")
        via_order = {id(via): i for i, via in enumerate(pin_vias)}
        for blockage in self.blockages:
            blockage_core = blockage.get_core()
            (ll, ur) = blockage_core.rect
            match = None
            for pin in pin_index.query(ll.x, ll.y, ur.x, ur.y):
                if match is not None and pin_order[id(pin)] > pin_order[id(match)]:
                    continue
                if blockage_core.overlaps(pin.get_core()):
                    match = pin
            if match is None:
                for via in pin_vias.query(ll.x, ll.y, ur.x, ur.y):
                    if match is not None and via_order[id(via)] > via_order[id(match)]:
                        continue
                    via_core = via.get_core()
                    via_core.lpp = blockage_core.lpp
                    if blockage_core.overlaps(via_core):
                        match = via
            if match is not None:
                blockage.rename(match.name)


    def inflate_shape(self, shape):
        """ Inflate a given shape with spacing rules. """

        # Get the layer-specific spacing rule
        if self.get_zindex(shape.lpp) == 1:
            spacing = self.vert_layer_spacing
        else:
            spacing = self.horiz_layer_spacing
        # If the shape is wider than the supply wire width, its spacing can be
        # different
        wide = min(shape.width(), shape.height())
        if wide > self.layer_widths[0]:
            spacing = self.get_layer_space(self.get_zindex(shape.lpp), wide)

        # Shapes must keep their center lines away from any blockage to prevent
        # the nodes from being unconnected
        xdiff = self.track_wire - shape.width()
        ydiff = self.track_wire - shape.height()
        diff = snap(max(xdiff, ydiff) / 2)
        if diff > 0:
            spacing += diff

        # Add minimum unit to the spacing to keep nodes out of inflated regions
        spacing += drc["grid"]

        return shape.inflated_pin(spacing=spacing,
                                  extra_spacing=self.half_wire)


    def add_path(self, path):
        """ Add the route path to the layout. """

        nodes = self.prepare_path(path)
        shapes = self.add_route(nodes)
        return shapes


    def prepare_path(self, path):
        """
        Remove unnecessary nodes on the path to reduce the number of shapes in
        the layout.
        """

        nodes = [path[0]]
        direction = path[0].get_direction(path[1])
        candidate = path[1]
        for i in range(2, len(path)):
            node = path[i]
            current_direction = node.get_direction(candidate)
            # Skip the previous candidate since the current node follows the
            # same direction
            if direction == current_direction:
                candidate = node
            else:
                nodes.append(candidate)
                direction = current_direction
                candidate = node
        if candidate not in nodes:
            nodes.append(candidate)
        return nodes


    def add_route(self, nodes):
        """
        Custom `add_route` function since `hierarchy_layout.add_route` isn't
        working for this router.
        """

        new_wires = []
        new_vias = []
        for i in range(0, len(nodes) - 1):
            start = nodes[i].center
            end = nodes[i + 1].center
            direction = nodes[i].get_direction(nodes[i + 1])
            diff = start - end
            offset = start.min(end)
            offset = vector(offset.x - self.half_wire,
                            offset.y - self.half_wire)
            if direction == (1, 1): # Via
                offset = vector(start.x, start.y)
                via = self.design.add_via_center(layers=self.layers,
                                                 offset=offset)
                new_vias.append(via)
            else: # Wire
                wire = self.design.add_rect(layer=self.get_layer(start.z),
                                            offset=offset,
                                            width=abs(diff.x) + self.track_wire,
                                            height=abs(diff.y) + self.track_wire)
                new_wires.append(wire)
        return new_wires, new_vias


    def write_debug_gds(self, gds_name, g=None, source=None, target=None):
        """ Write the debug GDSII file for the router. """

        self.add_router_info(g, source, target)
        self.design.gds_write(gds_name)
        self.del_router_info()


    def add_router_info(self, g=None, source=None, target=None):
        """
        Add debug information to the text layer about the graph and router.
        """

        # Display the inflated blockage
        if g:
            for blockage in self.blockages:
                if blockage in g.graph_blockages:
                    self.add_object_info(blockage, "blockage{}++[{}]".format(self.get_zindex(blockage.lpp), blockage.name))
                else:
                    self.add_object_info(blockage, "blockage{}[{}]".format(self.get_zindex(blockage.lpp), blockage.name))
            for node in g.nodes:
                offset = (node.center.x, node.center.y)
                self.design.add_label(text="n{}".format(node.center.z),
                                      layer="text",
                                      offset=offset)
        else:
            for blockage in self.blockages:
                self.add_object_info(blockage, "blockage{}".format(self.get_zindex(blockage.lpp)))
        for pin in self.fake_pins:
            self.add_object_info(pin, "fake")
        if source:
            self.add_object_info(source, "source")
        if target:
            self.add_object_info(target, "target")


    def del_router_info(self):
        """ Delete router information from the text layer. """

        lpp = tech_layer["text"]
        self.design.objs = [x for x in self.design.objs if x.lpp != lpp]


    def add_object_info(self, obj, label):
        """ Add debug information to the text layer about an object. """

        ll, ur = obj.rect
        self.design.add_rect(layer="text",
                             offset=ll,
                             width=ur.x - ll.x,
                             height=ur.y - ll.y)
        self.design.add_label(text=label,
                              layer="text",
                              offset=ll)
