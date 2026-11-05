# Automated Magneto-Optic Kerr Effect (MOKE) System

This repository includes the code for an automated Magneto-Optic Kerr Effect (MOKE) system.

The repository is made up of two main parts. The [src/](/src/) folder includes the code that is run on an microcontroller (e.g., motor control, g-code parsing, etc.), which is written in `C++`. The [pc/](/pc/) folder includes the code that is run on the computer (e.g., user interface, experimental instrument communication, etc.), which is written in `Python`.

## Optical Schematics

![Optical Schematics](/README/optical_layout_schematics_real_original.jpg)

### Paramters

- **PEM Modulator:**
    - **Retardation:** 0.5 wavelength
    - **Modulator Frequency:** 50,077.93 Hz
- **Laser:**
    - **Wavelength:** 635.00 nm
- [**PCX Lens:**](https://www.edmundoptics.com/p/250mm-diameter-x-250mm-fl-633nm-v-coat-pcx-lens/20058/)
    - **Focal length (mm)**: 25.00 @ 587.6nm
    - **Diameter (mm)**: 25.0 +0.0/-0.025
    - **AR Coating**: Laser V-Coat (633nm)

## Electronics

- **Microcontroller:** Arduino UNO R3
- **Motor Driver:** DQ542MA
- **Joystick:** [KY-023](https://www.amazon.com/dp/B0DH2G1PVP)

### Pin Configuration

| Module Name       | Module Pin    | Arduino Pin   |
| -                 | -             | -             |
| DQ542MA (x-axis)  | PUL+          | 5             |
| DQ542MA (x-axis)  | PUL-          | GND           |
| DQ542MA (x-axis)  | DIR+          | 4             |
| DQ542MA (x-axis)  | DIR-          | GND           |
| DQ542MA (y-axis)  | PUL+          | 7             |
| DQ542MA (y-axis)  | PUL-          | GND           |
| DQ542MA (y-axis)  | DIR+          | 6             |
| DQ542MA (y-axis)  | DIR-          | GND           |
| KY-023            | GND           | GND           |
| KY-023            | 5V            | 5V            |
| KY-023            | VRx           | A0            |
| KY-023            | VRy           | A2            |
| KY-023            | SW            | A4            |

### Motor Driver Switch Configuration

- **SW1: OFF**
- SW2: ON
- SW3: ON
- **SW4: OFF**
- **SW5: OFF**
- SW6: ON
- SW7: ON
- SW8: ON

## Communication Protocol

The communication between the Arduino UNO and the computer is through serial. It is a text-based communication (ASCII) with a baud rate is `115200`. The messages sent from the computer to the Arduino UNO use standard **g-code** syntax, while the messages sent from the Arduino UNO to the computer use `x,y` format (no space). Each message ends with a new line (`\n`).

### G-Code Table

| Code  | Description                                   | Code_Example              |
| -     | -                                             | -                         |
| G0    | Rapid move (Default feed rate (F) is 500)     | G0 X-10 Y5 F500           |
| G1    | Slow move                                     | G1 X20 Y2 F500            |
| G90   | Absolute mode ( default )                     | G90                       |
| G91   | Relative mode                                 | G91                       |
| G92   | Set current position as a new coordinate.     | G92 X0 Y0                 |

### Units

| Quantity      | Example       | Unit              | Data Type |
| -             | -             | -                 | -         |
| Coordinates   | X-10 Y5       | steps             | `int`     |
| Feed rates    | F1000         | steps per second  | `int`     |

## User Interface

### Installation

```bash
pip install pyserial
pip install tk
pip install numpy
pip install matplotlib
```