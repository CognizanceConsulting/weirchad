"""Fit gauge: lesson 1 calibration part.

Tells you how much clearance your printer and filament need for
press, snug and loose fits. Edit the numbers below and re-run:

    python3 fit_gauge.py

All dimensions in millimetres.
"""
import math
from pathlib import Path

import cadquery as cq

OUT = Path(__file__).parent

# ---- Parameters -----------------------------------------------------------
PLATE_L, PLATE_W, PLATE_T = 100.0, 44.0, 6.0
CORNER_R = 3.0
PITCH = 15.0                      # centre to centre spacing of test features
X0 = -37.5                        # x of the first feature in each row

PIN_D = 8.0                       # test pin diameter (printed exactly nominal)
CLEARANCES = [0.00, 0.10, 0.15, 0.20, 0.30, 0.40]   # hole dia minus pin dia

# Bolt clearance holes, ISO 273 "normal" fit
BOLT_HOLES = [("M3", 3.4), ("M4", 4.5), ("M5", 5.5), ("M6", 6.6)]

# Captive nut pockets: label, bolt hole dia, nut across flats, pocket depth
NUT_POCKETS = [("M4N", 4.5, 7.0, 3.4), ("M5N", 5.5, 8.0, 4.2)]
NUT_CLEARANCE = 0.2               # added to across flats

EDGE_CHAMFER = 0.4                # breaks hole edges, hides elephant foot
TEXT_SIZE, TEXT_DEPTH = 3.2, 0.6
ROW1_Y, ROW2_Y = 7.0, -8.0
LABEL1_Y, LABEL2_Y = 17.0, -18.0


def hole_cutter(d: float, t: float, c: float) -> cq.Workplane:
    """Through hole with a chamfer on both faces, as one revolved solid."""
    r = d / 2
    profile = [(0, -0.01), (r + c, -0.01), (r + c, 0), (r, c),
               (r, t - c), (r + c, t), (r + c, t + 0.01), (0, t + 0.01)]
    return cq.Workplane("XZ").polyline(profile).close().revolve(
        360, (0, 0, 0), (0, 1, 0))


def hex_pocket(af: float, depth: float, t: float) -> cq.Workplane:
    """Hex pocket open to the top face. af = across flats."""
    circum_d = af / math.cos(math.radians(30))
    return (cq.Workplane("XY").workplane(offset=t - depth)
            .polygon(6, circum_d).extrude(depth + 0.01))


def label(text: str, x: float, y: float, t: float) -> cq.Workplane:
    return (cq.Workplane("XY").workplane(offset=t - TEXT_DEPTH)
            .center(x, y).text(text, TEXT_SIZE, TEXT_DEPTH + 0.01,
                               halign="center", valign="center"))


def make_plate() -> cq.Workplane:
    plate = (cq.Workplane("XY").box(PLATE_L, PLATE_W, PLATE_T,
                                    centered=(True, True, False))
             .edges("|Z").fillet(CORNER_R))

    # Row 1: pin fit holes, tightest on the left
    for i, clr in enumerate(CLEARANCES):
        x = X0 + i * PITCH
        plate = plate.cut(hole_cutter(PIN_D + clr, PLATE_T, EDGE_CHAMFER)
                          .translate((x, ROW1_Y, 0)))
        plate = plate.cut(label(f"{clr:.2f}", x, LABEL1_Y, PLATE_T))

    # Row 2: bolt clearance holes, then captive nut pockets
    for i, (name, d) in enumerate(BOLT_HOLES):
        x = X0 + i * PITCH
        plate = plate.cut(hole_cutter(d, PLATE_T, EDGE_CHAMFER)
                          .translate((x, ROW2_Y, 0)))
        plate = plate.cut(label(name, x, LABEL2_Y, PLATE_T))

    for j, (name, d, af, depth) in enumerate(NUT_POCKETS):
        x = X0 + (len(BOLT_HOLES) + j) * PITCH
        plate = plate.cut(hole_cutter(d, PLATE_T, EDGE_CHAMFER)
                          .translate((x, ROW2_Y, 0)))
        plate = plate.cut(hex_pocket(af + NUT_CLEARANCE, depth, PLATE_T)
                          .translate((x, ROW2_Y, 0)))
        plate = plate.cut(label(name, x, LABEL2_Y, PLATE_T))
    return plate


def make_pin() -> cq.Workplane:
    """Knob sits on the bed, pin prints upright so it stays round."""
    knob_d, knob_h = 16.0, 4.0
    pin_len = PLATE_T + 8.0
    knob = (cq.Workplane("XY").circle(knob_d / 2).extrude(knob_h)
            .faces("<Z").chamfer(0.5))
    pin = (cq.Workplane("XY").workplane(offset=knob_h)
           .circle(PIN_D / 2).extrude(pin_len)
           .faces(">Z").chamfer(0.6))
    return knob.union(pin)


if __name__ == "__main__":
    parts = {"fit-gauge-plate": make_plate(), "fit-gauge-pin": make_pin()}
    for name, part in parts.items():
        solid = part.val()
        bb = solid.BoundingBox()
        assert solid.isValid(), f"{name} is not a valid solid"
        cq.exporters.export(part, str(OUT / f"{name}.step"))
        cq.exporters.export(part, str(OUT / f"{name}.stl"),
                            tolerance=0.01, angularTolerance=0.1)
        print(f"{name}: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, "
              f"volume {solid.Volume() / 1000:.2f} cm3, "
              f"solids {len(part.solids().vals())}")
