# Magneto-Optic Kerr Effect (MOKE) System Automation

## Hardware

- **Microcontroller:** Arduino UNO R3
- **Motor Driver:** DQ542MA
- **Joystick:** [KY-023](https://www.amazon.com/dp/B0DH2G1PVP)

### Pin Configuration

| Module Name       | Module Pin    | Arduino Pin   |
| -                 | -             | -             |
| DQ542MA (x-axis)  | PUL+          | 2             |
| DQ542MA (x-axis)  | PUL-          | GND           |
| DQ542MA (x-axis)  | DIR+          | 3             |
| DQ542MA (x-axis)  | DIR-          | GND           |
| DQ542MA (y-axis)  | PUL+          | 4             |
| DQ542MA (y-axis)  | PUL-          | GND           |
| DQ542MA (y-axis)  | DIR+          | 5             |
| DQ542MA (y-axis)  | DIR-          | GND           |
| KY-023            | GND           | GND           |
| KY-023            | 5V            | 5V            |
| KY-023            | VRx           | A0            |
| KY-023            | VRy           | A1            |
| KY-023            | SW            | 6             |

### Motor Driver Switch Configuration

- **SW1: OFF**
- SW2: ON
- SW3: ON
- **SW4: OFF**
- **SW5: OFF**
- SW6: ON
- SW7: ON
- SW8: ON