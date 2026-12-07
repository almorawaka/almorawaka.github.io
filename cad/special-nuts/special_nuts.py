"""
Parametric "special nut" models for SolidWorks (exported as STEP + STL).

Run:  pip install cadquery && python special_nuts.py
Edit the dimensions in the PARAMETERS section and re-run to regenerate.

Threads are modelled as a plain bore at the thread minor diameter (the usual
SolidWorks practice). After opening the STEP in SolidWorks, add
Insert > Annotations > Cosmetic Thread on the bore edge to show the thread.
All units are millimetres.
"""
import math
import cadquery as cq

# ---------------------------------------------------------------- PARAMETERS
FLANGE_NUT = dict(  # M10 x 1.5 hex flange nut (approx. ISO 4161)
    thread_d=10.0, pitch=1.5, across_flats=15.0, hex_height=7.0,
    flange_d=21.8, flange_t=2.0, total_height=10.0,
)
CASTLE_NUT = dict(  # M12 x 1.75 castle (slotted) nut (approx. ISO 7035 / DIN 935)
    thread_d=12.0, pitch=1.75, across_flats=18.0, height=15.0,
    crown_d=17.0, crown_height=4.5, slots=6, slot_w=3.5, slot_depth=4.0,
)
KNURLED_NUT = dict(  # M6 x 1.0 knurled thumb nut with collar (approx. DIN 466)
    thread_d=6.0, pitch=1.0, head_d=18.0, head_h=7.5,
    collar_d=10.0, collar_h=4.5, knurl_count=36, knurl_depth=0.6,
)
# ---------------------------------------------------------------------------


def minor_d(d, p):
    """ISO metric internal thread minor diameter (D1 = D - 1.0825 P)."""
    return d - 1.0825 * p


def chamfered_hex(af, h, chamfer_angle=30.0):
    """Hex prism with the standard 30 deg chamfer on top and bottom corners."""
    corner_d = af / math.cos(math.radians(30))
    hexagon = cq.Workplane("XY").polygon(6, corner_d).extrude(h)
    # Intersect with a double cone to get the classic nut chamfer
    drop = (corner_d - af) / 2 * math.tan(math.radians(chamfer_angle))
    profile = (
        cq.Workplane("XZ")
        .polyline([(0, 0), (af / 2, 0), (corner_d / 2 + 0.01, drop),
                   (corner_d / 2 + 0.01, h - drop), (af / 2, h), (0, h)])
        .close()
        .revolve(360, (0, 0, 0), (0, 1, 0))
    )
    return hexagon.intersect(profile)


def threaded_bore(part, d, p, h):
    """Cut the minor-diameter bore with 90 deg countersinks at both ends."""
    d1 = minor_d(d, p)
    part = part.cut(cq.Workplane("XY").circle(d1 / 2).extrude(h))
    cs = (d * 1.05 - d1) / 2  # countersink depth for a 90 deg chamfer
    for z, sign in ((0, 1), (h, -1)):
        cone = cq.Solid.makeCone(d * 1.05 / 2, d1 / 2 - 0.001, cs,
                                 cq.Vector(0, 0, z), cq.Vector(0, 0, sign))
        part = part.cut(cq.Workplane().add(cone))
    return part


def flange_nut(p):
    flange = (cq.Workplane("XY").circle(p["flange_d"] / 2).extrude(p["flange_t"])
              .faces(">Z").edges().chamfer(0.6))
    # tapered cone from flange up to hex
    cone = cq.Workplane().add(cq.Solid.makeCone(
        p["flange_d"] / 2 - 0.6, p["across_flats"] / 2,
        p["total_height"] - p["hex_height"] - p["flange_t"],
        cq.Vector(0, 0, p["flange_t"])))
    hex_z = p["total_height"] - p["hex_height"]
    hexpart = chamfered_hex(p["across_flats"], p["hex_height"]).translate((0, 0, hex_z))
    body = flange.union(cone).union(hexpart)
    return threaded_bore(body, p["thread_d"], p["pitch"], p["total_height"])


def castle_nut(p):
    body = chamfered_hex(p["across_flats"], p["height"] - p["crown_height"])
    crown = (cq.Workplane("XY").workplane(offset=p["height"] - p["crown_height"])
             .circle(p["crown_d"] / 2).extrude(p["crown_height"])
             .faces(">Z").edges().chamfer(0.5))
    body = body.union(crown)
    # each through-cut rectangle makes two opposite slots (use an even slot count)
    for i in range(p["slots"] // 2):
        ang = 360.0 / p["slots"] * i
        slot = (cq.Workplane("XY").workplane(offset=p["height"] - p["slot_depth"])
                .rect(p["crown_d"] * 1.2, p["slot_w"]).extrude(p["slot_depth"] + 1)
                .rotate((0, 0, 0), (0, 0, 1), ang))
        body = body.cut(slot)
    return threaded_bore(body, p["thread_d"], p["pitch"], p["height"])


def knurled_nut(p):
    head = cq.Workplane("XY").circle(p["head_d"] / 2).extrude(p["head_h"])
    # straight knurl: V-grooves around the head
    g = p["knurl_depth"]
    w = math.pi * p["head_d"] / p["knurl_count"] * 0.5
    groove = (cq.Workplane("XY")
              .polyline([(p["head_d"] / 2 - g, 0), (p["head_d"] / 2 + 0.5, w / 2 + 0.3),
                         (p["head_d"] / 2 + 0.5, -w / 2 - 0.3)]).close()
              .extrude(p["head_h"]))
    for i in range(p["knurl_count"]):
        head = head.cut(groove.rotate((0, 0, 0), (0, 0, 1), 360.0 / p["knurl_count"] * i))
    edge_ch = cq.Workplane("XZ").polyline([
        (p["head_d"] / 2 - 0.8, 0), (p["head_d"] / 2 + 1, 0), (p["head_d"] / 2 + 1, 1.8)]
    ).close().revolve(360, (0, 0, 0), (0, 1, 0))
    head = head.cut(edge_ch).cut(edge_ch.mirror("XY").translate((0, 0, p["head_h"])))
    collar = (cq.Workplane("XY").workplane(offset=p["head_h"])
              .circle(p["collar_d"] / 2).extrude(p["collar_h"])
              .faces(">Z").edges().chamfer(0.5))
    body = head.union(collar)
    return threaded_bore(body, p["thread_d"], p["pitch"], p["head_h"] + p["collar_h"])


if __name__ == "__main__":
    parts = {
        "M10_hex_flange_nut": flange_nut(FLANGE_NUT),
        "M12_castle_nut": castle_nut(CASTLE_NUT),
        "M6_knurled_thumb_nut": knurled_nut(KNURLED_NUT),
    }
    for name, part in parts.items():
        cq.exporters.export(part, f"{name}.step")
        cq.exporters.export(part, f"{name}.stl", tolerance=0.01, angularTolerance=0.1)
        s = part.val()
        bb = s.BoundingBox()
        print(f"{name}: valid={s.isValid()} volume={s.Volume():.1f} mm^3 "
              f"size={bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
