#!/usr/bin/env python3
"""Generate G-code that wipes the nozzle over a rectangular wiper pad.

The nozzle travels to a park position, optionally waits for the nozzle
temperature and turns the print fan on, dives into the pad, runs a zigzag
along the pad (strokes in X, stepping in Y), then a zigzag across the pad
(strokes in Y, stepping in X), lifts and returns to the park position,
where it optionally keeps the fan running for a while and turns it off.

The pad is given by its left front top corner; it extends towards +X
(width), +Y (depth) and -Z (height).
"""

import argparse
import math
import sys

Point = tuple[float, float, float]


def fmt(value: float) -> str:
    text = f"{value:.3f}".rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


def steps(start: float, end: float, spacing: float) -> list[float]:
    """Evenly spaced positions from start to end, both included, at most spacing apart."""
    count = max(1, math.ceil(abs(end - start) / spacing - 1e-9))
    return [start + (end - start) * i / count for i in range(count)] + [end]


def zigzag(
    stroke_from: float, stroke_to: float, offsets: list[float]
) -> list[tuple[float, float]]:
    """(stroke, offset) points of a zigzag: one stroke per offset, alternating direction."""
    points = []
    for i, offset in enumerate(offsets):
        a, b = (stroke_from, stroke_to) if i % 2 == 0 else (stroke_to, stroke_from)
        points += [(a, offset), (b, offset)]
    return points


def move(feedrate: float, src: Point | None, dst: Point) -> str | None:
    """G1 to dst with the axes that differ from src; None for a zero-length move."""
    axes = [
        f"{name}{fmt(d)}"
        for name, s, d in zip("XYZ", src or (None,) * 3, dst)
        if s is None or fmt(s) != fmt(d)
    ]
    return f"G1 {' '.join(axes)} F{fmt(feedrate)}" if axes else None


def generate(args: argparse.Namespace) -> list[str]:
    left, front, top = args.corner
    right = left + args.width
    back = front + args.depth
    wipe_z = top - args.plunge
    park = tuple(args.park)
    park_z = park[2]
    f = args.feedrate

    along = zigzag(left, right, steps(front, back, args.spacing))
    # The across pass starts at the corner where the along pass ended.
    end_x, end_y = along[-1]
    across = zigzag(
        end_y,
        front if end_y == back else back,
        steps(end_x, left if end_x == right else right, args.spacing),
    )
    last_y, last_x = across[-1]

    path: list[Point | str] = [
        (left, front, park_z),
        (left, front, wipe_z),
        "; zigzag along the wiper",
    ]
    path += [(x, y, wipe_z) for x, y in along[1:]]
    path.append("; zigzag across the wiper")
    path += [(x, y, wipe_z) for y, x in across[1:]]
    path += [(last_x, last_y, park_z), park]

    lines = [
        "; nozzle wipe - start",
        f"; pad X{fmt(left)}..{fmt(right)} Y{fmt(front)}..{fmt(back)} top Z{fmt(top)}, wipe Z{fmt(wipe_z)}",
        "G90",
        move(f, None, park),
    ]
    if args.temperature is not None:
        lines.append(f"M109 R{fmt(args.temperature)}")
    if args.fan_seconds is not None:
        lines.append(f"M106 S{args.fan_speed}")

    pos = park
    for item in path:
        if isinstance(item, str):
            lines.append(item)
        else:
            lines.append(move(f, pos, item))
            pos = item

    if args.fan_seconds is not None:
        if args.fan_seconds > 0:
            lines += ["M400", f"G4 P{round(args.fan_seconds * 1000)}"]
        lines.append("M107")
    lines.append("; nozzle wipe - end")
    return [line for line in lines if line is not None]


def positive(text: str) -> float:
    value = float(text)
    if value <= 0:
        raise argparse.ArgumentTypeError(f"must be > 0, got {text}")
    return value


def non_negative(text: str) -> float:
    value = float(text)
    if value < 0:
        raise argparse.ArgumentTypeError(f"must be >= 0, got {text}")
    return value


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument(
        "--width", type=positive, default=32.0, help="pad size along X [mm]"
    )
    parser.add_argument(
        "--depth", type=positive, default=7.0, help="pad size along Y [mm]"
    )
    parser.add_argument(
        "--height", type=positive, default=3.0, help="pad size along Z [mm]"
    )
    parser.add_argument(
        "--corner",
        type=float,
        nargs=3,
        metavar=("X", "Y", "Z"),
        default=[1.0, -8.0, 3.0],
        help="left front top corner of the pad [mm]",
    )
    parser.add_argument(
        "--park",
        type=float,
        nargs=3,
        metavar=("X", "Y", "Z"),
        default=[0.0, -4.0, 5.0],
        help="position before and after the wipe [mm]",
    )
    parser.add_argument(
        "--feedrate",
        type=positive,
        default=5000.0,
        help="feedrate of all moves [mm/min]",
    )
    parser.add_argument(
        "--plunge",
        type=float,
        default=1,
        help="how deep the nozzle dives below the pad top [mm]",
    )
    parser.add_argument(
        "--spacing",
        type=positive,
        default=5.0,
        help="maximum distance between zigzag strokes [mm]",
    )
    parser.add_argument(
        "--temperature",
        type=positive,
        default=170,
        help="wait at the park position until the nozzle heats or cools to this temperature (M109 R) [degC]",
    )
    parser.add_argument(
        "--fan-seconds",
        type=non_negative,
        default=2,
        help="turn the print fan on before the wipe and off this many seconds after it [s]",
    )
    parser.add_argument(
        "--fan-speed",
        type=int,
        default=255,
        help="print fan PWM for --fan-seconds (1-255)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=argparse.FileType("w"),
        default=sys.stdout,
        help="output file",
    )
    args = parser.parse_args(argv)

    if not 0 <= args.plunge <= args.height:
        parser.error(f"--plunge must be within 0..{fmt(args.height)} (pad height)")
    if args.park[2] <= args.corner[2]:
        parser.error("park Z must be above the pad top")
    if not 1 <= args.fan_speed <= 255:
        parser.error("--fan-speed must be within 1..255")
    return args


def main(argv: list[str]) -> None:
    args = parse_args(argv)
    args.output.write("\n".join(generate(args)) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
