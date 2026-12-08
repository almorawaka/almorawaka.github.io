# Threaded stud, 35 mm, with 27 mm hex and M12 tapped hole

![preview](preview.png)

| Feature | Value |
|---|---|
| Overall length | 43 mm (8 mm hex + 35 mm thread) |
| Hex collar | 27 mm across flats (31.2 mm across corners) × 8 mm, 30° corner chamfers |
| Outer thread | Ø21 crest / Ø19 root, pitch 14.5 ÷ 8 = 1.8125 mm, right-hand, 35 mm long |
| Outer thread end | 1 mm × 45° chamfer at the free end; a small relief groove where it meets the hex |
| **Centre hole** | **M12 × 1.75 internal thread, through all 43 mm** |
| Hole bore (minor Ø) | 10.106 mm (use a 10.2 mm drill when machining) |
| Hole thread roots (major Ø) | 12.0 mm |
| Hole ends | 0.5 mm × 90° countersink |

The hole fits the measured screw: Ø11.6 over the threads, Ø10 core, 6 threads in 10.5 mm, which is a standard M12 × 1.75.

Files: `threaded_stud_35mm_hex27.step` (open in SolidWorks), `threaded_stud_35mm_hex27.stl` (exact size),
`threaded_stud.py` (source: change `LENGTH`, `HEX_AF`, `HEX_H`, `IN_CLEARANCE` and re-run).

## 3D-printing versions (looser hole)
Printed holes come out small, so the exact M12 hole is too tight for a real screw.
The `print/` folder has the same part with a looser M12 hole. The hole is wider all round by the given gap; the outside is unchanged.

| File | Gap per side | Hole bore Ø | Hole thread root Ø |
|---|---|---|---|
| `threaded_stud_35mm_hex27.stl` | 0 (exact ISO) | 10.11 | 12.00 |
| `print/threaded_stud_35mm_hex27_clear020.stl` | 0.2 mm | 10.51 | 12.40 |
| `print/threaded_stud_35mm_hex27_clear030.stl` | 0.3 mm | 10.71 | 12.60 |
| `print/threaded_stud_35mm_hex27_clear040.stl` | 0.4 mm | 10.91 | 12.80 |

`print/test_ring_8mm_clear0XX.stl` are 8 mm tall threaded rings for each gap. Print all three (about 15 minutes),
find the one your screw turns into by hand, then print the full part with that gap.
Print with the **hex face down on the bed**, no supports, and X-Y hole compensation set to 0.

## Model it yourself in SolidWorks
1. **Hex:** new Part. On the Top Plane, sketch a Polygon with 6 sides, inscribed circle **Ø27**. Extrude **8 mm**.
2. **Stud:** on the top face of the hex, sketch a circle **Ø21**. Extrude **35 mm**.
3. **Chamfers:** chamfer the free end of the stud **1 mm × 45°**. Optionally, Revolved Cut a 30° cone on the hex corners.
4. **Outer thread:** Insert > Features > **Thread**. Pick the free end edge of the stud, Up To Selection = the hex top face.
   Type **Metric Die**, Override diameter **21**, Override pitch **1.8125**, **Cut thread**, right-hand.
   (Older versions: Helix pitch 1.8125, height 35, then Swept Cut a 0.906 mm wide × 1 mm deep triangle.)
5. **Centre hole:** Hole Wizard on the hex bottom face at the centre: **Straight Tap**, ISO, **M12 × 1.75**,
   **Through All**. Tick *Cosmetic thread* (light) or *Remove thread* (modelled).

**Faster option:** skip step 4 and use **Insert > Annotations > Cosmetic Thread** (Ø19 minor, pitch 1.8125) on the stud.
