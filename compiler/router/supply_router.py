# See LICENSE for licensing information.
#
# Copyright (c) 2016-2024 Regents of the University of California, Santa Cruz
# All rights reserved.
#
from openram import debug
from openram.base.vector import vector
from openram import OPTS
from .graph import graph
from .graph_shape import graph_shape
from .router import router


class supply_router(router):
    """
    This is the supply router that uses the Hanan grid graph method.
    """

    def __init__(self, layers, design, bbox=None, pin_type=None, extra_supply_pins=None):

        # `router` is the base router class
        router.__init__(self, layers, design, bbox)

        # Side supply pin type
        # (can be "top", "bottom", "right", "left", and "ring")
        self.pin_type = pin_type
        # New pins are the side supply pins
        self.new_pins = {}
        # Supply pins find_pins cannot see, by supply name (IHP: sram_1bank's collectors)
        self.extra_supply_pins = extra_supply_pins or {}


    def route(self, vdd_name="vdd", gnd_name="gnd"):
        """ Route the given pins in the given order. """
        debug.info(1, "Running router for {} and {}...".format(vdd_name, gnd_name))

        # Save pin names
        self.vdd_name = vdd_name
        self.gnd_name = gnd_name

        # Prepare gdsMill to find pins and blockages
        self.prepare_gds_reader()

        # Find pins to be routed
        self.find_pins(vdd_name)
        self.find_pins(gnd_name)

        self.inject_extra_pins()

        # IHP: the router cannot reach an m1 pin (see drop_unreachable_pins)
        if OPTS.tech_name == "ihp":
            self.drop_unreachable_pins(vdd_name)
            self.drop_unreachable_pins(gnd_name)

        # Find blockages and vias
        self.find_blockages()
        self.find_vias()

        # Convert blockages and vias if they overlap a pin
        self.convert_vias()
        self.convert_blockages()

        # Add side pins
        if self.pin_type in ["top", "bottom", "right", "left"]:
            self.add_side_pin(vdd_name)
            self.add_side_pin(gnd_name)
        elif self.pin_type == "ring":
            self.add_ring_pin(vdd_name)
            self.add_ring_pin(gnd_name)
        else:
            debug.warning("Side supply pins aren't created.")

        # Add vdd and gnd pins as blockages as well
        # NOTE: This is done to make vdd and gnd pins DRC-safe
        for pin in self.all_pins:
            self.blockages.append(self.inflate_shape(pin))

        # Route vdd and gnd
        routed_count = 0
        routed_max = len(self.pins[vdd_name]) + len(self.pins[gnd_name])
        for pin_name in [vdd_name, gnd_name]:
            pins = self.pins[pin_name]
            # IHP: routing statistics per net
            if OPTS.tech_name == "ihp":
                from collections import Counter
                layer_hist = Counter(getattr(p, "layer", "?") for p in pins)
                n_fake = sum(1 for p in pins if p in self.fake_pins)
                skip_hist = Counter()
                n_routed = 0
                debug.info(1, "[supply] {}: {} pins ({} fake) by layer {}".format(
                    pin_name, len(pins), n_fake, dict(layer_hist)))
            # Which pins are joined (IHP: to repair edges dropped by the short guard)
            parent = {p: p for p in pins}
            def find(p):
                while parent[p] is not p:
                    parent[p] = parent[parent[p]]
                    p = parent[p]
                return p
            def union(a, b):
                parent[find(a)] = find(b)
            guarded = []
            # Route closest pins according to the minimum spanning tree
            for source, target in self.get_mst_pairs(list(pins)):
                # Create the graph
                g = graph(self)
                g.create_graph(source, target)
                # Find the shortest path from source to target
                path = g.find_shortest_path()
                # If no path is found, throw an error (or warn-and-skip for IHP)
                if path is None:
                    if OPTS.tech_name == "ihp":
                        layer_src = getattr(source, "layer", "")
                        layer_tgt = getattr(target, "layer", "")
                        skip_hist[tuple(sorted((layer_src, layer_tgt)))] += 1
                        # m1 pins are joined by cell abutment: no warning for those
                        if layer_src != "m1" or layer_tgt != "m1":
                            debug.warning("Couldn't route from {} to {}. Skipping (DRC may fail).".format(source, target))
                        else:
                            debug.info(1, "[supply] {}: no m1 route {} -> {}, assumed joined".format(
                                pin_name, source, target))
                            union(source, target)
                        continue
                    self.write_debug_gds(gds_name="{}error.gds".format(OPTS.openram_temp), g=g, source=source, target=target)
                    debug.error("Couldn't route from {} to {}.".format(source, target), -1)
                # IHP: drop a route that would touch the opposite supply (a short).
                # That can cut a block off the net; repair_guarded reconnects it.
                if OPTS.tech_name == "ihp" and self.path_hits_opposite_net(path, pin_name):
                    skip_hist[("short-guard", "short-guard")] += 1
                    guarded.append((source, target))
                    continue
                # Create the path shapes on layout
                new_wires, new_vias = self.add_path(path)
                # Find the recently added shapes
                self.find_blockages(pin_name, new_wires)
                self.find_vias(new_vias)
                # Report routed count
                routed_count += 1
                union(source, target)
                if OPTS.tech_name == "ihp":
                    n_routed += 1
                debug.info(2, "Routed {} of {} supply pins".format(routed_count, routed_max))
            if OPTS.tech_name == "ihp":
                n_routed += self.repair_guarded(pin_name, pins, guarded, find, union)
                debug.info(1, "[supply] {}: routed {} edges, SKIPPED {} edges; skip layer-pairs {}".format(
                    pin_name, n_routed, sum(skip_hist.values()), dict(skip_hist)))

    def repair_guarded(self, pin_name, pins, guarded, find, union, max_tries=40):
        """
        IHP: reconnect the pieces that MST edges dropped by the short guard left
        apart. For each such edge whose ends are still not joined, try other pin
        pairs between the two pieces (nearest first) until one routes without
        touching the opposite net. Returns the number of routes added.
        """
        added = 0
        for source, target in guarded:
            if find(source) is find(target):
                continue
            side_a = [p for p in pins if find(p) is find(source)]
            side_b = [p for p in pins if find(p) is find(target)]
            pairs = sorted(((a.distance(b), i, j) for i, a in enumerate(side_a)
                            for j, b in enumerate(side_b)), key=lambda t: t[0])
            for _, i, j in pairs[:max_tries]:
                a, b = side_a[i], side_b[j]
                g = graph(self)
                g.create_graph(a, b)
                path = g.find_shortest_path()
                if path is None or self.path_hits_opposite_net(path, pin_name):
                    continue
                new_wires, new_vias = self.add_path(path)
                self.find_blockages(pin_name, new_wires)
                self.find_vias(new_vias)
                union(a, b)
                added += 1
                break
            else:
                debug.warning("[supply] {}: could not reconnect {} after dropping the route to {}".format(
                    pin_name, source, target))
        debug.info(1, "[supply] {}: {} guarded edges, {} repair routes".format(pin_name, len(guarded), added))
        return added


    def path_hits_opposite_net(self, path, pin_name):
        """
        IHP: True if the wires/vias of this path would overlap a (spacing-inflated)
        blockage of the opposite supply.
        """
        opposite = self.gnd_name if pin_name == self.vdd_name else self.vdd_name
        opp = [b for b in self.blockages if getattr(b, "name", None) == opposite]
        if not opp:
            return False

        # The path's wire/via footprints, as add_path would draw them
        nodes = self.prepare_path(path)
        rects = []  # list of (zindex, ll, ur)
        for i in range(len(nodes) - 1):
            s = nodes[i].center
            e = nodes[i + 1].center
            direction = nodes[i].get_direction(nodes[i + 1])
            if direction == (1, 1):  # via: footprint on both layers
                ll = vector(s.x - self.half_wire, s.y - self.half_wire)
                ur = vector(s.x + self.half_wire, s.y + self.half_wire)
                for z in {int(s.z), int(e.z)}:
                    rects.append((z, ll, ur))
            else:  # wire on layer s.z
                ll = vector(min(s.x, e.x) - self.half_wire, min(s.y, e.y) - self.half_wire)
                ur = vector(max(s.x, e.x) + self.half_wire, max(s.y, e.y) + self.half_wire)
                rects.append((int(s.z), ll, ur))

        for (z, ll, ur) in rects:
            for b in opp:
                if self.get_zindex(b.lpp) != z:
                    continue
                bll, bur = b.rect
                if ll.x < bur.x and ur.x > bll.x and ll.y < bur.y and ur.y > bll.y:
                    return True
        return False


    def drop_unreachable_pins(self, pin_name):
        """
        IHP: take the m1 pins out of the set the MST connects. A route "to" an m1
        pin ends on m4 above it (get_zindex puts every non-horizontal layer at the
        vertical one), so it reaches nothing but counts as joined, and blocks
        behind it stayed off the net. The m1 rails are reached through their m3/m4
        power pins; an m1 pin without one is reported. They stay blockages.
        """
        pins = self.pins[pin_name]
        low = [p for p in pins if getattr(p, "layer", None) == "m1"]
        rest = [p for p in pins if getattr(p, "layer", None) != "m1"]
        for p in low:
            if not any(p.xoverlaps(q) and p.yoverlaps(q) for q in rest):
                debug.warning("[supply] {}: m1 pin {} has no m3/m4 pin over it; not routed".format(pin_name, p))
        self.pins[pin_name] = set(rest)
        debug.info(1, "[supply] {}: dropped {} m1 pins from routing".format(pin_name, len(low)))

    def inject_extra_pins(self):
        """ Add the extra_supply_pins (pin_layout objects) to the pin set. """
        for pin_name, pins in self.extra_supply_pins.items():
            pin_set = self.pins.get(pin_name, set())
            added = 0
            for p in pins:
                a, b = p.ll(), p.ur()
                ll = vector(min(a.x, b.x), min(a.y, b.y))
                ur = vector(max(a.x, b.x), max(a.y, b.y))
                # Skip degenerate shapes (a mirror transform can invert corners)
                if ll.x >= ur.x or ll.y >= ur.y:
                    continue
                new_pin = graph_shape(pin_name, [ll, ur], p.layer)
                # Skip if already covered by an existing pin of the same net
                if new_pin.core_contained_by_any(pin_set):
                    continue
                pin_set.add(new_pin)
                added += 1
            self.pins[pin_name] = pin_set
            self.all_pins.update(pin_set)
            debug.info(1, "[supply] injected {} extra {} collector pins; set size now {}".format(
                added, pin_name, len(pin_set)))

    def add_side_pin(self, pin_name, side, num_vias=3, num_fake_pins=4):
        """ Add supply pin to one side of the layout. """

        ll, ur = self.bbox
        vertical = side in ["left", "right"]
        inner = pin_name == self.gnd_name

        # Calculate wires' wideness
        wideness = self.track_wire * num_vias + self.track_space * (num_vias - 1)

        # Calculate the offset for the inner ring
        if inner:
            margin = wideness * 2
        else:
            margin = 0

        # Calculate the lower left coordinate
        if side == "top":
            offset = vector(ll.x + margin, ur.y - wideness - margin)
        elif side == "bottom":
            offset = vector(ll.x + margin, ll.y + margin)
        elif side == "left":
            offset = vector(ll.x + margin, ll.y + margin)
        elif side == "right":
            offset = vector(ur.x - wideness - margin, ll.y + margin)

        # Calculate width and height
        shape = ur - ll
        if vertical:
            shape_width = wideness
            shape_height = shape.y
        else:
            shape_width = shape.x
            shape_height = wideness
        if inner:
            if vertical:
                shape_height -= margin * 2
            else:
                shape_width -= margin * 2

        # Add this new pin
        layer = self.get_layer(int(vertical))
        pin = self.design.add_layout_pin(text=pin_name,
                                         layer=layer,
                                         offset=offset,
                                         width=shape_width,
                                         height=shape_height)

        # Add fake pins on this new pin evenly
        fake_pins = []
        if vertical:
            space = (shape_height - (2 * wideness) - num_fake_pins * self.track_wire) / (num_fake_pins + 1)
            start_offset = vector(offset.x, offset.y + wideness)
        else:
            space = (shape_width - (2 * wideness) - num_fake_pins * self.track_wire) / (num_fake_pins + 1)
            start_offset = vector(offset.x + wideness, offset.y)
        for i in range(1, num_fake_pins + 1):
            if vertical:
                offset = vector(start_offset.x, start_offset.y + i * (space + self.track_wire))
                ll = vector(offset.x, offset.y - self.track_wire)
                ur = vector(offset.x + wideness, offset.y)
            else:
                offset = vector(start_offset.x + i * (space + self.track_wire), start_offset.y)
                ll = vector(offset.x - self.track_wire, offset.y)
                ur = vector(offset.x, offset.y + wideness)
            rect = [ll, ur]
            fake_pin = graph_shape(name=pin_name,
                                   rect=rect,
                                   layer_name_pp=layer)
            fake_pins.append(fake_pin)
        return pin, fake_pins


    def add_ring_pin(self, pin_name, num_vias=3, num_fake_pins=4):
        """ Add the supply ring to the layout. """

        # Add side pins
        new_pins = []
        for side in ["top", "bottom", "right", "left"]:
            new_shape, fake_pins = self.add_side_pin(pin_name, side, num_vias, num_fake_pins)
            ll, ur = new_shape.rect
            rect = [ll, ur]
            layer = self.get_layer(side in ["left", "right"])
            new_pin = graph_shape(name=pin_name,
                                  rect=rect,
                                  layer_name_pp=layer)
            new_pins.append(new_pin)
            self.pins[pin_name].update(fake_pins)
            self.fake_pins.extend(fake_pins)

        # Add vias to the corners
        shift = self.track_wire + self.track_space
        half_wide = self.track_wire / 2
        for i in range(4):
            ll, ur = new_pins[i].rect
            if i % 2:
                top_left = vector(ur.x - (num_vias - 1) * shift - half_wide, ll.y + (num_vias - 1) * shift + half_wide)
            else:
                top_left = vector(ll.x + half_wide, ur.y - half_wide)
            for j in range(num_vias):
                for k in range(num_vias):
                    offset = vector(top_left.x + j * shift, top_left.y - k * shift)
                    self.design.add_via_center(layers=self.layers,
                                               offset=offset)

        # Save side pins for routing
        self.new_pins[pin_name] = new_pins
        for pin in new_pins:
            self.blockages.append(self.inflate_shape(pin))


    def get_mst_pairs(self, pins):
        """
        Return the pin pairs from the minimum spanning tree in a graph that
        connects all pins together.
        """

        pin_count = len(pins)

        # Create an adjacency matrix that connects all pins
        edges = [[0] * pin_count for i in range(pin_count)]
        for i in range(pin_count):
            for j in range(pin_count):
                # Skip if they're the same pin
                if i == j:
                    continue
                # Skip if both pins are fake
                if pins[i] in self.fake_pins and pins[j] in self.fake_pins:
                    continue
                dist = pins[i].distance(pins[j])
                if OPTS.tech_name == "ihp":
                    layer_i = getattr(pins[i], "layer", "")
                    layer_j = getattr(pins[j], "layer", "")
                    # Prefer ring-to-m4 edges over m1-to-m3/m4 ones
                    if layer_i != layer_j and ("m1" in (layer_i, layer_j)) and ("m4" in (layer_i, layer_j) or "m3" in (layer_i, layer_j)):
                        dist *= 10.0
                    if (pins[i] in self.fake_pins or pins[j] in self.fake_pins) and ("m4" in (layer_i, layer_j)):
                        dist *= 0.1
                edges[i][j] = dist

        pin_connected = [False] * pin_count
        pin_connected[0] = True

        # Add the minimum cost edge in each iteration (Prim's)
        mst_pairs = []
        for i in range(pin_count - 1):
            min_cost = float("inf")
            s = 0
            t = 0
            # Iterate over already connected pins
            for m in range(pin_count):
                # Skip if not connected
                if not pin_connected[m]:
                    continue
                # Iterate over this pin's neighbors
                for n in range(pin_count):
                    # Skip if already connected or isn't a neighbor
                    if pin_connected[n] or edges[m][n] == 0:
                        continue
                    # Choose this edge if it's better the the current one
                    if edges[m][n] < min_cost:
                        min_cost = edges[m][n]
                        s = m
                        t = n
            pin_connected[t] = True
            mst_pairs.append((pins[s], pins[t]))

        return mst_pairs


    def get_new_pins(self, name):
        """ Return the new supply pins added by this router. """

        return self.new_pins[name]
