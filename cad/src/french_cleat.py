"""French cleat picture-frame mount: a wall cleat and a frame cleat with matching 45° bevels.

Axes: X along the wall, Y out from the wall (wall at Y=0), Z up.
"""

import build123d as bd
from cad import model

LENGTH = model.param("length", 200.0)
THICKNESS = model.param("thickness", 12.0)
HEIGHT = model.param("height", 40.0)
WALL_SCREW = model.param("wall_screw_hole", 4.5)
FRAME_SCREW = model.param("frame_screw_hole", 3.5)


def _extrude_profile(points, length):
    face = bd.make_face(bd.Polyline(*points, close=True)).moved(bd.Location(plane=bd.Plane.YZ))
    return bd.extrude(face, amount=length).moved(bd.Location((-length / 2, 0, 0)))


def _countersunk(xs, z, y_face, into, hole_d, csk_d):
    """Holes along Y through the cleat, countersunk on the face at y_face; `into` is +1 or -1."""
    depth = (csk_d - hole_d) / 2
    tools = []
    for x in xs:
        drill = bd.Cylinder(hole_d / 2, 200, rotation=(-90, 0, 0)).moved(bd.Location((x, 0, z)))
        cone = bd.Cone(csk_d / 2, hole_d / 2, depth, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        cone = cone.moved(bd.Location((x, y_face, z), (-90 * into, 0, 0)))
        tools += [drill, cone]
    return tools


def _hole_xs(length):
    return [-(length / 2 - 25), 0.0, length / 2 - 25]


def wall_cleat_body(length, t, h, hole_d):
    # Top bevel rises from the wall (z=h-t) to the front (z=h), forming a pocket against the wall.
    body = _extrude_profile([(0, 0), (t, 0), (t, h), (0, h - t)], length)
    for tool in _countersunk(_hole_xs(length), (h - t) / 2, t, -1, hole_d, hole_d * 2):
        body -= tool
    body.label = "wall_cleat"
    body.color = "#b08850"
    return body


def frame_cleat_body(length, t, h, hole_d):
    # Bottom bevel mirrors the wall cleat's top; screws go in from the wall side into the frame back.
    body = _extrude_profile([(0, 0), (t, t), (t, h), (0, h)], length)
    for tool in _countersunk(_hole_xs(length), (h + t) / 2, 0, 1, hole_d, hole_d * 2):
        body -= tool
    body.label = "frame_cleat"
    body.color = "#7a5c3a"
    return body


@model
def wall_cleat():
    body = wall_cleat_body(LENGTH, THICKNESS, HEIGHT, WALL_SCREW)
    assert abs(body.bounding_box().size.Z - HEIGHT) < 1e-6
    return body


@model
def frame_cleat():
    return frame_cleat_body(LENGTH, THICKNESS, HEIGHT, FRAME_SCREW)


@model
def french_cleat():
    wall = wall_cleat().shape
    frame = frame_cleat().shape.moved(bd.Location((0, 0, HEIGHT - THICKNESS)))
    frame.label = "frame_cleat"
    return bd.Compound(children=[wall, frame], label="french_cleat")


if __name__ == "__main__":
    wall_cleat()
    frame_cleat()
    french_cleat()
