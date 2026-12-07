# 255 mm threaded part (from hand sketch)

![preview](preview.png)

| Dimension | Value |
|---|---|
| Length | 255 mm |
| Major (crest) Ø | 21 mm |
| Minor (root) Ø | 19 mm |
| Pitch | 14.5 ÷ 8 = 1.8125 mm (≈ 14 threads per inch) |
| Thread | Sharp 60°-style V, right-hand, about 141 turns |
| Ends | 1 mm × 45° chamfer |

Files: `threaded_rod_255mm.step` (open in SolidWorks), `threaded_rod_255mm.stl` (3D printing), `threaded_255.py` (source; edit and re-run to change sizes).

## Open the file in SolidWorks
**File > Open**, set the file type to **STEP**, choose `threaded_rod_255mm.step`. It imports as one solid body with the real thread.

## Or model it yourself in SolidWorks (about 5 minutes)
1. **Rod:** new Part. Sketch on the Top Plane: a circle of **Ø21**. Extruded Boss **255 mm**.
2. **End chamfers:** Chamfer both circular end edges, **1 mm × 45°**.
3. **Thread:** Insert > Features > **Thread** (SolidWorks 2016 or later).
   - Edge: the end circle of the rod. Start offset 0.
   - End condition: **Up To Selection**, pick the other end face (or Blind 255 mm).
   - Type: **Metric Die**. Pick any size, then tick **Override diameter = 21** and **Override pitch = 1.8125**.
   - Thread method: **Cut thread**. Right-hand.

   On older versions: draw a **Helix/Spiral** (pitch 1.8125, height 255, start Ø21) on the end face, then
   **Swept Cut** a triangle 0.906 mm wide × 1 mm deep (top on Ø21, tip on Ø19) along it.

**Faster option:** just extrude Ø21 × 255 and add **Insert > Annotations > Cosmetic Thread** (minor Ø19, pitch 1.8125).
It's fine for drawings, and it keeps the model light.
