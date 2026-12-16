# See LICENSE for licensing information.
#
# Copyright (c) 2016-2024 Regents of the University of California, Santa Cruz
# All rights reserved.
#
"""
Spatial index for router shapes (performance only).

`shape_list` behaves like the plain list the routers used for blockages and
vias (same order, same `remove` semantics) but also keeps a uniform grid of
the shapes' rectangles, so that "which shapes overlap this rectangle" is a
lookup in a few grid cells instead of a scan over every shape of the design.
Queries return candidates in list order; callers still apply the exact
original predicate to every candidate, so the results are unchanged.
"""
from collections.abc import MutableSequence
from math import floor


class shape_list(MutableSequence):
    """
    An ordered list of shapes with a grid index on each shape's `rect`.

    Shapes must not change their `rect` while they are in the list (the
    routers never do that: merged shapes grow before they are appended).
    Plain-list operations that move elements around (insert, item
    assignment, sort, ...) are supported but rebuild the index.
    """

    # Grid cell size in microns. Routing shapes are small compared to this,
    # big supply pins and rings span a few dozen cells.
    cell = 4.0

    def __init__(self, iterable=()):
        self._items = {}      # seq -> shape, in list order
        self._cells = {}      # (ix, iy) -> {seq: None}, insertion ordered
        self._spans = {}      # seq -> cell span of the shape
        self._keys = {}       # equality key -> [seq, ...] ascending
        self._types = {}      # class -> {seq: None}
        self._next = 0
        self._list = None     # cached plain list, None when stale
        for shape in iterable:
            self.append(shape)

    # ---------------------------------------------------------------- utils
    @staticmethod
    def eq_key(shape):
        """
        Key under which two shapes are equal exactly when
        `pin_layout.__eq__` says so (same class, lpp and rectangle).
        """
        (ll, ur) = shape.rect
        return (type(shape), shape.lpp, ll.x, ll.y, ur.x, ur.y)

    def _span(self, x0, y0, x1, y1):
        c = self.cell
        return (floor(x0 / c), floor(y0 / c), floor(x1 / c), floor(y1 / c))

    def _add(self, shape):
        seq = self._next
        self._next += 1
        self._items[seq] = shape
        (ll, ur) = shape.rect
        span = self._span(ll.x, ll.y, ur.x, ur.y)
        self._spans[seq] = span
        cells = self._cells
        for ix in range(span[0], span[2] + 1):
            for iy in range(span[1], span[3] + 1):
                bucket = cells.get((ix, iy))
                if bucket is None:
                    cells[(ix, iy)] = {seq: None}
                else:
                    bucket[seq] = None
        self._keys.setdefault(self.eq_key(shape), []).append(seq)
        self._types.setdefault(type(shape), {})[seq] = None
        self._list = None
        return seq

    def _drop(self, seq):
        shape = self._items.pop(seq)
        span = self._spans.pop(seq)
        cells = self._cells
        for ix in range(span[0], span[2] + 1):
            for iy in range(span[1], span[3] + 1):
                bucket = cells[(ix, iy)]
                del bucket[seq]
                if not bucket:
                    del cells[(ix, iy)]
        key = self.eq_key(shape)
        seqs = self._keys[key]
        seqs.remove(seq)
        if not seqs:
            del self._keys[key]
        seqs = self._types[type(shape)]
        del seqs[seq]
        if not seqs:
            del self._types[type(shape)]
        self._list = None
        return shape

    def _rebuild(self, shapes):
        self._items = {}
        self._cells = {}
        self._spans = {}
        self._keys = {}
        self._types = {}
        self._next = 0
        self._list = None
        for shape in shapes:
            self._add(shape)

    def _as_list(self):
        if self._list is None:
            self._list = list(self._items.values())
        return self._list

    # ---------------------------------------------------------- list protocol
    def __len__(self):
        return len(self._items)

    def __iter__(self):
        return iter(self._as_list())

    def __getitem__(self, index):
        return self._as_list()[index]

    def __setitem__(self, index, value):
        shapes = list(self._as_list())
        shapes[index] = value
        self._rebuild(shapes)

    def __delitem__(self, index):
        shapes = list(self._as_list())
        del shapes[index]
        self._rebuild(shapes)

    def insert(self, index, value):
        if index >= len(self._items):
            self._add(value)
            return
        shapes = list(self._as_list())
        shapes.insert(index, value)
        self._rebuild(shapes)

    def append(self, value):
        self._add(value)

    def extend(self, values):
        for value in list(values):
            self._add(value)

    def __iadd__(self, values):
        self.extend(values)
        return self

    def clear(self):
        self._rebuild([])

    def sort(self, *args, **kwargs):
        shapes = list(self._as_list())
        shapes.sort(*args, **kwargs)
        self._rebuild(shapes)

    def reverse(self):
        self._rebuild(list(reversed(self._as_list())))

    def __contains__(self, value):
        try:
            key = self.eq_key(value)
        except AttributeError:
            return value in self._as_list()
        if self._keys.get(key):
            return True
        # Shapes of another class can still compare equal (`item == value`)
        return any(item is value or item == value
                   for seq in self._other_type_seqs(type(value))
                   for item in (self._items[seq],))

    def remove(self, value):
        """ Remove the first shape equal to `value`, like `list.remove`. """
        seq = self.first_equal(value)
        if seq is None:
            raise ValueError("shape_list.remove(x): x not in list")
        self._drop(seq)

    def first_equal(self, value):
        """ Return the seq of the first shape equal to `value`, or None. """
        best = None
        seqs = self._keys.get(self.eq_key(value))
        if seqs:
            best = seqs[0]
        # Shapes of a different class can still compare equal to `value`
        # (list.remove calls item == value); they are rare, check them all.
        for seq in self._other_type_seqs(type(value)):
            if best is not None and seq >= best:
                break
            item = self._items[seq]
            if item is value or item == value:
                best = seq
                break
        return best

    def _other_type_seqs(self, cls):
        """ Seqs (ascending) of the shapes whose class isn't `cls`. """
        if len(self._types) == 1 and cls in self._types:
            return []
        seqs = []
        for other, members in self._types.items():
            if other is not cls:
                seqs.extend(members)
        seqs.sort()
        return seqs

    def __repr__(self):
        return "shape_list({!r})".format(self._as_list())

    # ---------------------------------------------------------------- queries
    def query_seqs(self, x0, y0, x1, y1):
        """
        Return the seqs (ascending, i.e. in list order) of the shapes whose
        rect may overlap the rectangle (a superset of the shapes that
        overlap it, edges included).
        """
        span = self._span(x0, y0, x1, y1)
        cells = self._cells
        found = set()
        if (span[2] - span[0] + 1) * (span[3] - span[1] + 1) > len(cells):
            for (ix, iy), bucket in cells.items():
                if span[0] <= ix <= span[2] and span[1] <= iy <= span[3]:
                    found.update(bucket)
        else:
            for ix in range(span[0], span[2] + 1):
                for iy in range(span[1], span[3] + 1):
                    bucket = cells.get((ix, iy))
                    if bucket:
                        found.update(bucket)
        return sorted(found)

    def query(self, x0, y0, x1, y1):
        """
        Return the shapes, in list order, whose rect overlaps the rectangle
        (edges included).
        """
        items = self._items
        result = []
        for seq in self.query_seqs(x0, y0, x1, y1):
            shape = items[seq]
            (ll, ur) = shape.rect
            if ll.x <= x1 and x0 <= ur.x and ll.y <= y1 and y0 <= ur.y:
                result.append(shape)
        return result

    def get(self, seq):
        """ Return the shape with the given seq, or None if removed. """
        return self._items.get(seq)

