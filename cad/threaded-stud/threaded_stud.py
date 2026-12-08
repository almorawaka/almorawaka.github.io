"""
Threaded stud (35 mm; originally 255 mm) from the hand sketch: Ø21 crest, Ø19 root, pitch 14.5/8 mm,
with an integral 27 mm hex collar on one end and an M12 x 1.75 internal thread through the centre.
Real helical V-thread (not cosmetic), right-hand. Units: mm.

Built by cutting a helical V-groove out of a Ø21 blank one turn at a time
(a single 140-turn sweep is too much for the CAD kernel and cuts incorrectly).
Run:  pip install cadquery && python threaded_stud.py
"""
import math
import cadquery as cq

LENGTH = 35.0
D_MAJOR = 21.0           # thread tips (crest)
D_MINOR = 19.0           # thread roots
PITCH = 14.5 / 8         # 1.8125 mm
END_CHAMFER = 1.0        # 45 deg chamfer at each end (0 for none)

# Internal (tapped) thread through the centre, for an M12 x 1.75 screw
# (screw measured: Ø11.6 over threads, Ø10 core, 6 threads in 10.5 mm)
IN_D = 12.0              # internal thread major diameter (thread roots in the hole)
IN_PITCH = 1.75
IN_D1 = IN_D - 1.0825 * IN_PITCH   # ISO minor diameter = bore = 10.106 mm
# Integral hex collar on one end (for a spanner); the 35 mm thread sits on top of it
HEX_AF = 27.0            # across flats (spanner size)
HEX_H = 8.0              # height
HEX_CHAMFER_ANGLE = 30.0 # standard nut chamfer on the corners

IN_CLEARANCE = 0.0       # extra radial gap for 3D printing (hole grows by 2x this); 0 = exact ISO
IN_COUNTERSINK = 0.5     # 90 deg countersink depth at each end of the hole (0 for none)

r_root, r_tip = D_MINOR / 2, D_MAJOR / 2
depth = r_tip - r_root
r_out = r_tip + 0.02                # groove profile pokes just outside the blank
half_tip = 0.49 * PITCH             # groove half-width at the crest diameter (sharp V)
k = half_tip / depth                # half-width growth per mm of radius
half_out = k * (r_out - r_root)     # stays < PITCH/2, so turns never touch


def one_turn_groove(z0):
    helix = cq.Wire.makeHelix(PITCH, PITCH, r_out, center=cq.Vector(0, 0, z0))
    return (cq.Workplane("XZ")
            .polyline([(r_out, z0 - half_out), (r_root, z0), (r_out, z0 + half_out)])
            .close()
            .sweep(cq.Workplane().add(helix), isFrenet=True)
            .val())


def build():
    ext = 2 * PITCH                                  # thread runs past both ends, trimmed later
    blank = cq.Workplane("XY").workplane(offset=-ext).circle(r_tip).extrude(LENGTH + 2 * ext).val()
    turn = one_turn_groove(-ext)
    n = math.ceil((LENGTH + 2 * ext) / PITCH)
    rod = blank.cut(*[turn.translate(cq.Vector(0, 0, i * PITCH)) for i in range(n)])
    straight = rod.intersect(cq.Workplane("XY").circle(r_tip + 0.5).extrude(LENGTH).val())

    # check against the exact volume of an ideal thread of this profile
    steps = 2000
    removed_per_mm = sum(2 * math.pi * (r_root + (i + .5) * depth / steps)
                         * 2 * k * (i + .5) * depth / steps / PITCH * depth / steps
                         for i in range(steps))
    expected = math.pi * r_tip ** 2 * LENGTH - removed_per_mm * LENGTH
    err = abs(straight.Volume() - expected) / expected
    assert err < 1e-3, f"thread volume off by {err:.2%}"

    if END_CHAMFER <= 0:
        return straight
    c = END_CHAMFER + depth                          # 45 deg, END_CHAMFER deep at the root
    trim = (cq.Workplane("XY").circle(r_tip).extrude(LENGTH)
            .faces(">Z or <Z").edges().chamfer(c).val())
    return straight.intersect(trim)


def tap(part, length=None):
    """Cut an ISO metric internal thread (60 deg, P/8 root flat, P/4 crest) through the part."""
    length = LENGTH if length is None else length
    p = IN_PITCH
    r1, r_maj = IN_D1 / 2 + IN_CLEARANCE, IN_D / 2 + IN_CLEARANCE
    t30 = math.tan(math.radians(30))
    w_bore = 0.75 * p                     # groove width at the bore (leaves P/4 crest flat)
    w_root = w_bore - 2 * t30 * (r_maj - r1)   # = P/8 root flat at the major diameter
    r_in = r1 - 0.05                      # start inside the bore for a clean cut
    w_in = w_bore + 2 * t30 * (r1 - r_in)

    ext = 2 * p
    z0 = -ext
    helix = cq.Wire.makeHelix(p, p, r_in, center=cq.Vector(0, 0, z0))
    turn = (cq.Workplane("XZ")
            .polyline([(r_in, z0 - w_in / 2), (r_maj, z0 - w_root / 2),
                       (r_maj, z0 + w_root / 2), (r_in, z0 + w_in / 2)])
            .close()
            .sweep(cq.Workplane().add(helix), isFrenet=True)
            .val())
    n = math.ceil((length + 2 * ext) / p)
    before = part.Volume()
    bore = cq.Workplane("XY").workplane(offset=-1).circle(r1).extrude(length + 2).val()
    part = part.cut(bore).cut(*[turn.translate(cq.Vector(0, 0, i * p)) for i in range(n)])

    # check: removed volume = bore + ideal thread groove
    steps = 2000
    groove_per_mm = sum(2 * math.pi * (r1 + (i + .5) * (r_maj - r1) / steps)
                        * (w_bore - 2 * t30 * (i + .5) * (r_maj - r1) / steps) / p
                        * (r_maj - r1) / steps for i in range(steps))
    expected = (math.pi * r1 ** 2 + groove_per_mm) * length
    err = abs((before - part.Volume()) - expected) / expected
    assert err < 2e-3, f"internal thread volume off by {err:.2%}"

    if IN_COUNTERSINK > 0:
        rc = r_maj + IN_COUNTERSINK
        for z, d in ((0, 1), (length, -1)):
            cone = cq.Solid.makeCone(rc, 0, rc, cq.Vector(0, 0, z - d * 0.0), cq.Vector(0, 0, d))
            part = part.cut(cone)
    return part


def hex_collar():
    corner_d = HEX_AF / math.cos(math.radians(30))
    hexagon = cq.Workplane("XY").polygon(6, corner_d).extrude(HEX_H).val()
    drop = (corner_d - HEX_AF) / 2 * math.tan(math.radians(HEX_CHAMFER_ANGLE))
    chamfer_body = (cq.Workplane("XZ")
                    .polyline([(0, 0), (HEX_AF / 2, 0), (corner_d / 2 + 0.01, drop),
                               (corner_d / 2 + 0.01, HEX_H - drop), (HEX_AF / 2, HEX_H), (0, HEX_H)])
                    .close().revolve(360, (0, 0, 0), (0, 1, 0)).val())
    return hexagon.intersect(chamfer_body)


def stud_with_hex():
    """Hex collar at z = 0..HEX_H, threaded stud above it, M12 hole through everything."""
    collar = hex_collar()
    stud = build().translate(cq.Vector(0, 0, HEX_H))
    part = collar.fuse(stud).clean()
    expected = collar.Volume() + stud.Volume()
    assert abs(part.Volume() - expected) / expected < 1e-4, "hex/stud union failed"
    return tap(part, HEX_H + LENGTH)


def report(name, part):
    bb = part.BoundingBox()
    print(f"{name}: valid={part.isValid()} volume={part.Volume():.0f} mm^3 "
          f"size={bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm")


if __name__ == "__main__":
    # exact ISO model for SolidWorks / machining
    rod = stud_with_hex()
    report("threaded_stud_35mm_hex27", rod)
    cq.exporters.export(rod, "threaded_stud_35mm_hex27.step")
    cq.exporters.export(rod, "threaded_stud_35mm_hex27.stl", tolerance=0.02, angularTolerance=0.2)

    # 3D-print versions with a looser hole, plus short 8 mm test rings (no hex)
    full_length = LENGTH
    for c in (0.2, 0.3, 0.4):
        IN_CLEARANCE = c
        tag = f"0{int(round(c * 100)):02d}"
        part = stud_with_hex()
        report(f"print/threaded_stud_35mm_hex27_clear{tag}", part)
        cq.exporters.export(part, f"print/threaded_stud_35mm_hex27_clear{tag}.stl",
                            tolerance=0.02, angularTolerance=0.2)
        LENGTH = 8.0
        ring = tap(build())
        report(f"print/test_ring_8mm_clear{tag}", ring)
        cq.exporters.export(ring, f"print/test_ring_8mm_clear{tag}.stl", tolerance=0.02, angularTolerance=0.2)
        LENGTH = full_length
    IN_CLEARANCE = 0.0
