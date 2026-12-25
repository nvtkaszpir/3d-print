# nozzle wiper

Small scipt in python to generate a zigzag for nozzle wiping, add it as
start gcode.

![generated gcode nozzle wiper preview](nozzle_wiper_preview.png)

Tested with Core One L with the wiper on the left, using
[Prusa CORE One L (C1L) Nozzle Wiper](https://www.printables.com/model/1483284-prusa-core-one-l-c1l-nozzle-wiper) by `bkerler`

<!-- markdownlint-disable -->
```text
usage: nozzle_wiper.py [-h] [--width WIDTH] [--depth DEPTH] [--height HEIGHT]
                       [--corner X Y Z] [--park X Y Z] [--feedrate FEEDRATE]
                       [--plunge PLUNGE] [--spacing SPACING]
                       [--temperature TEMPERATURE] [--fan-seconds FAN_SECONDS]
                       [--fan-speed FAN_SPEED] [-o OUTPUT]

Generate G-code that wipes the nozzle over a rectangular wiper pad. The nozzle
travels to a park position, optionally waits for the nozzle temperature and
turns the print fan on, dives into the pad, runs a zigzag along the pad
(strokes in X, stepping in Y), then a zigzag across the pad (strokes in Y,
stepping in X), lifts and returns to the park position, where it optionally
keeps the fan running for a while and turns it off. The pad is given by its
left front top corner; it extends towards +X (width), +Y (depth) and -Z
(height).

options:
  -h, --help            show this help message and exit
  --width WIDTH         pad size along X [mm] (default: 32.0)
  --depth DEPTH         pad size along Y [mm] (default: 7.0)
  --height HEIGHT       pad size along Z [mm] (default: 3.0)
  --corner X Y Z        left front top corner of the pad [mm] (default: [1.0,
                        -8.0, 3.0])
  --park X Y Z          position before and after the wipe [mm] (default:
                        [0.0, -4.0, 5.0])
  --feedrate FEEDRATE   feedrate of all moves [mm/min] (default: 5000.0)
  --plunge PLUNGE       how deep the nozzle dives below the pad top [mm]
                        (default: 1)
  --spacing SPACING     maximum distance between zigzag strokes [mm] (default:
                        5.0)
  --temperature TEMPERATURE
                        wait at the park position until the nozzle heats or
                        cools to this temperature (M109 R) [degC] (default:
                        170)
  --fan-seconds FAN_SECONDS
                        turn the print fan on before the wipe and off this
                        many seconds after it [s] (default: 2)
  --fan-speed FAN_SPEED
                        print fan PWM for --fan-seconds (1-255) (default: 255)
  -o OUTPUT, --output OUTPUT
                        output file (default: <_io.TextIOWrapper
                        name='<stdout>' mode='w' encoding='utf-8'>)
```
<!-- markdownlint-disable -->
