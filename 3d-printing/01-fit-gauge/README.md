# 01. Fit gauge

A calibration part. It tells you how much clearance your printer and filament need, so every part designed after this fits the first time.

![Fit gauge preview](preview.png)

## Files

| File | Use |
| --- | --- |
| `fit-gauge-plate.step`, `fit-gauge-pin.step` | Import into Bambu Studio. STEP keeps curves smooth. |
| `fit-gauge-plate.stl`, `fit-gauge-pin.stl` | Mesh fallback. |
| `fit_gauge.py` | Parametric source (CadQuery). Edit the numbers at the top and re-run. |

## Print it

1. Open Bambu Studio and drag in both STEP files.
2. Plate flat on the bed with labels up. Pin with the knob on the bed.
3. 0.4 mm nozzle, 0.20 mm layers, the filament you plan to use for real parts.
4. No supports. No brim.

## Read it

**Top row.** Six holes for the 8.00 mm pin. The label is the extra diameter added to the hole in mm. Push the pin into each hole and note three numbers:

- Press fit: the first hole the pin enters with firm force.
- Snug fit: the first hole it slides into by hand and stays put.
- Loose fit: the first hole it drops through.

**Bottom row.** Clearance holes for M3, M4, M5 and M6 bolts at standard sizes (3.4, 4.5, 5.5 and 6.6 mm). Then two captive nut pockets for M4 and M5 nuts with 0.2 mm added across the flats.

Repeat the print for each new material. PETG, ASA and nylon all shrink differently from PLA.
