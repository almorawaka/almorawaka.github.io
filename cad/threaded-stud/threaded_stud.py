"""
Threaded stud (35 mm; originally 255 mm) from the hand sketch: Ø21 crest, Ø19 root, pitch 14.5/8 mm.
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


if __name__ == "__main__":
    rod = build()
    bb = rod.BoundingBox()
    print(f"valid={rod.isValid()} volume={rod.Volume():.0f} mm^3 "
          f"size={bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm, turns={LENGTH / PITCH:.1f}")
    cq.exporters.export(rod, "threaded_stud_35mm.step")
    cq.exporters.export(rod, "threaded_stud_35mm.stl", tolerance=0.02, angularTolerance=0.2)
