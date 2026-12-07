# Special nuts: CAD parts for SolidWorks

![preview](preview.png)

| Part | Thread | Key sizes | Files |
|---|---|---|---|
| Hex flange nut | M10 x 1.5 | 15 mm AF, Ø21.8 flange, 10 mm high | `M10_hex_flange_nut.step` / `.stl` |
| Castle (slotted) nut | M12 x 1.75 | 18 mm AF, 6 slots 3.5 wide x 4 deep, 15 mm high | `M12_castle_nut.step` / `.stl` |
| Knurled thumb nut | M6 x 1.0 | Ø18 knurled head, Ø10 collar, 12 mm high | `M6_knurled_thumb_nut.step` / `.stl` |

## Opening in SolidWorks
1. **File > Open**, set the file type to *STEP (*.step)*, then pick the file. Each one imports as one solid body.
2. The bore is modelled at the thread **minor diameter**. To show the thread, use
   **Insert > Annotations > Cosmetic Thread** on the bore edge. You can also re-cut it with the Hole Wizard.
3. Use the `.stl` files for 3D printing.

## Changing sizes
Edit the `PARAMETERS` block in `special_nuts.py`, then run:

```bash
pip install cadquery
python special_nuts.py
```
