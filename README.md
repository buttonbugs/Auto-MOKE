# Automated Magneto-Optic Kerr Effect (MOKE) System

**An integrated experimental platform for automated magneto-optical measurements and spatial characterization of thin-film materials.**

<p align="center">
    <img src="README/optical_layout_schematics_real_original.jpg" width="85%" alt="Automated MOKE measurement system">
</p>

<p align="center">
<img src="https://img.shields.io/badge/Language-C%2B%2B-blue?logo=cplusplus" alt="C++">
    <img src="https://img.shields.io/badge/Language-Python%203.13-blue?logo=python" alt="Python 3.13">
    <img src="https://img.shields.io/badge/Platform-Arduino%20UNO%20R3-green?logo=arduino" alt="Arduino UNO R3">
    <img src="https://img.shields.io/badge/Build-PlatformIO-orange?logo=platformio" alt="PlatformIO">
    <img src="https://img.shields.io/badge/Communication-GPIB%20%2F%20SCPI-lightgrey" alt="GPIB / SCPI">
    <img src="https://img.shields.io/badge/Motion%20Control-G--code-informational" alt="G-code">    
</p>

<p align="center">
    <strong>Experimental Physics | Optical Instrumentation | Embedded Systems | Motion Control | Hardware-Software Integration</strong>
</p>

## Overview

This project presents the design and implementation of an **automated Magneto-Optical Kerr Effect (MOKE) measurement system** for investigating magnetic properties and spatial variations in thin-film materials.

The system integrates two independently controlled subsystems:

1. **Measurement System:** An optical and magnetic-field measurement platform incorporating a laser-based MOKE setup, a photoelastic modulator (PEM), a lock-in amplifier, electromagnets, a programmable power supply, and a Gaussmeter.
2. **Automated Sample Positioning System:** A two-axis stepper-motor-driven positioning mechanism controlled by an Arduino UNO R3 through custom G-code commands.

A PC-based control application, developed in Python, coordinates the two subsystems. Measurement instruments communicate with the computer through GPIB using SCPI commands, while the Arduino communicates through USB serial using G-code at 115200 baud.

By combining automated sample positioning with magnetic-field-dependent optical measurements, the system enables measurements at multiple locations across a thin-film sample without requiring manual repositioning.

An additional optical modification using a plano-convex (PCX) lens was developed and implemented to address beam-position instability caused by small angular fluctuations in the mechanical positioning mechanism. This modification substantially improved optical detection reliability without requiring replacement of the existing motion tracks.

**The project brings together experimental physics, optical engineering, embedded C++ development, Python software engineering, instrument communication, and automated experimental control.**

## Key Features

- **Automated two-axis sample positioning:** Stepper-motor-driven X/Y motion using worm-gear-based positioning tracks.
- **Custom Arduino firmware:** A lightweight G-code parser implemented in C++ without relying on third-party Arduino libraries.
- **PC-based graphical interface:** Python/Tkinter application for controlling the measurement system.
- **GPIB/SCPI instrument integration:** Computer-controlled communication with the SR830 Lock-In Amplifier, Lake Shore 450 Gaussmeter, and KEPCO Power Supply.
- **Automated magnetic-field measurements:** Acquisition of lock-in amplifier in-phase voltage as a function of applied magnetic field.
- **Spatially resolved measurements:** Automated measurements at different sample coordinates.
- **Optical detection stabilization:** PCX lens implementation to reduce sensitivity to reflected-beam angular deviations.
- **Modular software architecture:** Separate modules for motor control, instrument communication, command handling, user interface, and data analysis.



# 1. Background: Magneto-Optical Kerr Effect (MOKE)

The Magneto-Optical Kerr Effect is a magneto-optical phenomenon in which the polarization state of light changes upon reflection from a magnetized material.

When linearly polarized light interacts with a magnetic sample, the reflected light can exhibit changes in polarization, including Kerr rotation and Kerr ellipticity.

These changes provide information about the magnetic properties of the material and make MOKE a useful non-destructive technique for investigating magnetic thin films.

Typical applications include:

- Magnetic hysteresis measurements.
- Magnetization reversal studies.
- Magnetic-field-dependent characterization.
- Spatial investigation of magnetic properties.
- Thin-film magnetic material characterization.

In this project, polarization-dependent optical intensity is detected using a photodiode and an SR830 DSP Lock-In Amplifier.

The principal measured quantity is the **in-phase voltage (X) returned by the lock-in amplifier**, which is positively related to the laser intensity detected by the photodiode under the configured measurement conditions.

By measuring this voltage as a function of the applied magnetic field, the system obtains the magneto-optical response of the sample.

---

# 2. System Architecture

The complete experimental platform consists of two major subsystems coordinated by a PC-based control application.

<p align="center">
    <img src="docs/images/system_architecture.png" width="95%" alt="Overall system architecture">
</p>

## 2.1 Measurement System

The measurement system integrates the optical MOKE setup, magnetic-field generation, and magnetic-field monitoring.

These components work together to acquire the magneto-optical response at each selected sample position.

### Optical Measurement Setup

<p align="center">
    <img src="README/optical_layout_schematics_real_labeled.png" width="95%" alt="Optical schematic of the MOKE system">
</p>

The optical system uses a 635 nm laser as its light source.

The laser beam follows the optical path described below:

1. The laser beam passes through the first polarizer, establishing its initial polarization state.
2. The beam passes through a photoelastic modulator (PEM), which periodically modulates its polarization state. The PEM is driven by a PEM 200 controller.
3. The beam reaches a beam splitter cube, which directs the incident beam toward the magnetic sample.
4. The sample is positioned between two electromagnets and reflects the incident light.
5. Due to the Magneto-Optical Kerr Effect, the polarization state of the reflected light is modified by the magnetization of the sample.
6. The reflected beam returns to the beam splitter cube and is redirected toward the detection path.
7. The reflected beam passes through the second polarizer (analyzer), converting polarization changes into intensity variations.
8. A photodiode converts the detected optical intensity into an electrical signal.
9. The electrical signal is connected to an SR830 DSP Lock-In Amplifier, which extracts the modulated signal component using the appropriate reference signal.

The lock-in amplifier provides noise rejection by detecting the signal within a narrow frequency bandwidth around its reference frequency, reducing the influence of unwanted environmental and electronic noise.

The computer communicates with the lock-in amplifier through GPIB using SCPI commands and acquires its in-phase voltage (X) for subsequent analysis.

### Major Optical Components

| Component                    | Function                                                                             |
| ---------------------------- | ------------------------------------------------------------------------------------ |
| 635 nm Laser                 | Provides the optical excitation source.                                              |
| First Polarizer              | Establishes the initial polarization state.                                          |
| Photoelastic Modulator (PEM) | Periodically modulates the polarization state of the incident light.                 |
| PEM 200                      | Drives and controls the photoelastic modulator.                                      |
| Beam Splitter Cube           | Separates the incident and reflected optical paths.                                  |
| Magnetic Sample              | Material under investigation.                                                        |
| Second Polarizer (Analyzer)  | Converts polarization changes into detectable intensity variations.                  |
| Photodiode                   | Converts optical intensity into an electrical signal.                                |
| SR830 DSP Lock-In Amplifier  | Extracts the modulated optical signal and provides the in-phase voltage measurement. |

### Magnetic-Field Generation and Monitoring

<p align="center">
    <img src="docs/images/electromagnet_sample_assembly.png" width="75%" alt="Electromagnet and sample assembly">
</p>

The magnetic sample is positioned between two electromagnets, which generate the magnetic field required for MOKE measurements.

A KEPCO programmable power supply provides the electrical power for the electromagnets. The computer communicates with the power supply through GPIB using SCPI commands, allowing computer-controlled operation of the magnetic-field generation system.

A Lake Shore 450 Gaussmeter is incorporated into the setup to monitor the magnetic field applied to the sample. It also communicates with the computer through GPIB using SCPI commands.

The three measurement instruments connected to the computer through GPIB are:

| Instrument                  | Function                                                                       | Communication |
| --------------------------- | ------------------------------------------------------------------------------ | ------------- |
| SR830 DSP Lock-In Amplifier | Measures the in-phase voltage (X) associated with the detected optical signal. | GPIB / SCPI   |
| KEPCO Power Supply          | Supplies electrical power to the electromagnets.                               | GPIB / SCPI   |
| Lake Shore 450 Gaussmeter   | Measures the magnetic field applied to the sample.                             | GPIB / SCPI   |

At each sample position, the system acquires the lock-in amplifier's in-phase voltage as a function of the applied magnetic field, providing the magneto-optical measurement data.

## 2.2 Automated Sample Positioning System

<p align="center">
    <img src="docs/images/automated_sample_stage.png" width="85%" alt="Automated sample positioning mechanism">
</p>

The automated positioning mechanism uses two stepper motors coupled to worm-gear-based motion tracks.

The two motors provide independent sample positioning along two perpendicular directions.

**Coordinate convention**

Although the MOKE sample holder physically moves in the XZ plane, this project adopts an X/Y coordinate convention in its software and motion-control implementation.

| Software coordinate | Physical direction              | Description                    |
| ------------------- | ------------------------------- | ------------------------------ |
| X                   | Horizontal                      | Horizontal sample positioning. |
| Y                   | Vertical (physical Z direction) | Vertical sample positioning.   |

The X/Y convention is maintained consistently throughout the Arduino firmware, G-code commands, Python control interface, and sample-coordinate definitions.

This convention also accommodates the laboratory's horizontally oriented sample-coordinate system used for other characterization techniques, including electrical resistance measurements.

By controlling both motors, the system can automatically position the sample at different coordinates and perform spatially resolved measurements.

### Hardware Configuration

The positioning system consists of:

- Arduino UNO R3.
- Two DQ542MA stepper motor drivers.
- Two stepper motors.
- Two worm-gear-based motion tracks.
- Motor power supply.
- PC-to-Arduino USB serial connection.

The Arduino controls the stepper motors through the two DQ542MA drivers.

A custom C++ firmware implementation handles motor control, command parsing, and serial communication.

Unlike conventional implementations that rely on external G-code parsing or motion-control libraries, this project implements its own G-code parser in [serial_handler.cpp](/src/serial_handler.cpp), using the Arduino framework without additional third-party Arduino libraries.

# 3. Software Architecture

The software is divided into two independently developed components:

1. Arduino firmware written in C++.
2. PC-side control and measurement application written in Python.

The two components communicate through different interfaces and serve different purposes.

<p align="center">
    <img src="docs/images/software_architecture.png" width="90%" alt="Software architecture and communication interfaces">
</p>

## 3.1 PC Application (Python)

The PC application is developed in Python 3.13 and uses Tkinter to provide a graphical user interface for experimental operation.

It coordinates instrument communication, sample positioning, measurement execution, and data analysis.

The main software modules are:

| File                    | Description                                                                       |
| ----------------------- | --------------------------------------------------------------------------------- |
| `main.py`               | Main application entry point.                                                     |
| `user_interface.py`     | Defines the graphical user interface.                                             |
| `control_panel.py`      | Implements the control panel for motor positioning.                           |
| `command_handler.py`    | Handles command generation and communication with the Arduino positioning system. |
| `instrument_manager.py` | Manages communication with GPIB instruments using PyVISA and SCPI commands.       |
| `data_analysis.py`      | Handles measurement data analysis (e.g., exchange bias and switching field calculation).                                                |
| `config.py`             | Stores application configuration parameters.                                      |
| `config_example.py`     | Provides an example for `config.py`.                                           |

### Instrument Communication: PyVISA

The `instrument_manager.py` module uses PyVISA to communicate with the measurement instruments through GPIB.

SCPI commands are used to control the instruments and retrieve measurement data.

The instrument communication layer provides access to:

- SR830 DSP Lock-In Amplifier.
- KEPCO Power Supply.
- Lake Shore 450 Gaussmeter.

This architecture separates instrument communication from the user interface and experimental workflow, making the software easier to maintain and extend.

### Graphical User Interface

<p align="center">
    <img src="README/user_interface.png" width="90%" alt="Python graphical control interface">
</p>

The graphical interface provides the computer-side controls for operating the experimental system.

It integrates the functions required for sample positioning, instrument control, and measurement operation.

The interface uses the same X/Y coordinate convention as the Arduino firmware.

## 3.2 Arduino Firmware (C++)

The Arduino firmware is developed in C++ using the Arduino framework and compiled through PlatformIO.

The firmware is responsible for:

- Receiving serial commands from the PC.
- Parsing custom G-code commands.
- Translating positioning commands into motor movements.
- Controlling the two stepper motor drivers.
- Handling joystick manual control.
- Managing motor-control configuration and related calculations.

The firmware uses a custom command-parsing implementation rather than an external G-code library.

### Firmware Modules

| File                    | Description                                     |
| ----------------------- | ----------------------------------------------- |
| `main.cpp`              | Main Arduino firmware entry point.              |
| `config.h`              | Hardware and firmware configuration.            |
| `serial_handler.cpp/.h` | Serial communication and custom G-code parsing. |
| `motor_driver.cpp/.h`   | Stepper motor driver control.                   |
| `joystick.cpp/.h`       | Handling joystick manual control.               |
| `math_tools.h`          | Mathematical utility functions.                 |

# 4. Communication Protocols

One of the central design aspects of this project is the integration of two different communication architectures.

## 4.1 PC-to-Instrument Communication: GPIB / SCPI

The PC communicates with the SR830 Lock-In Amplifier, KEPCO Power Supply, and Lake Shore 450 Gaussmeter through GPIB.

PyVISA is used to manage instrument communication, while SCPI commands provide the instrument-control interface.

| Instrument                | Interface | Protocol | Software Module         |
| ------------------------- | --------- | -------- | ----------------------- |
| SR830 Lock-In Amplifier   | GPIB      | SCPI     | `instrument_manager.py` |
| KEPCO Power Supply        | GPIB      | SCPI     | `instrument_manager.py` |
| Lake Shore 450 Gaussmeter | GPIB      | SCPI     | `instrument_manager.py` |

## 4.2 PC-to-Arduino Communication: Serial / Custom G-code

The PC communicates with the Arduino UNO R3 through a USB serial connection at 115200 baud.

The Arduino firmware implements a custom G-code parser in `serial_handler.cpp`, without relying on external G-code parsing or motion-control libraries.

The supported commands include absolute positioning, relative positioning, coordinate reassignment, rapid movement, and feed-controlled movement.

### Supported G-code Commands

| Command   | Parameters    | Description                                                       |
| -         | -             | -                                                                 |
| `G0`      | X, Y, F       | Execute a rapid positioning movement.                             |
| `G1`      | X, Y, F       | Execute a feed-controlled movement.                               |
| `F`       | Feed rate     | Specify the movement feed rate at the end of a G0 or G1 command.  |
| `G90`     | None          | Select absolute positioning mode.                                 |
| `G91`     | None          | Select relative positioning mode.                                 |
| `G92`     | X, Y          | Assign new coordinate values to the current physical position.    |

| Parameters    | Example       | Unit              | Data type |
| -             | -             | -                 | -         |
| Coordinates   | X-10 Y5       | steps             | `int`     |
| Feed rates    | F1000         | steps per second  | `int`     |

### Command Examples

```gcode
G90
G0 X100 Y50 F1000
G1 X150 Y80 F300
```

The first command selects absolute positioning mode. The subsequent commands move the sample to the specified coordinates.

Relative positioning can be selected using:

```gcode
G91
G0 X10 Y-5 F500
```

The movement is then interpreted relative to the current sample position.

The current physical position can also be assigned a new coordinate reference using `G92`. For example:

```gcode
G92 X0 Y0
```

This redefines the current position as the coordinate origin without requiring physical sample movement.

### Custom Motion-Control Architecture

Unlike conventional CNC controllers, this implementation is specifically designed for point-to-point sample positioning rather than coordinated machining paths.

Two important design characteristics distinguish this implementation from conventional CNC-style G-code motion control.

#### 1. Immediate Command Preemption (No Command Queue)

The firmware does not maintain a queue of pending movement commands.

When a new G-code command is received while the Arduino is still executing a previous movement, the new command immediately supersedes the ongoing movement. The controller then executes the newly received command without waiting for the previous movement to finish.

This behavior is intentional. The primary objective of the positioning system is to reach the desired sample coordinates rather than follow a prescribed movement trajectory.

Avoiding command buffering also makes manual positioning more convenient, particularly when commands are entered directly through a serial monitor.

#### 2. Independent X/Y Axis Motion

The two axes are controlled independently rather than through conventional coordinated linear interpolation.

For each movement command:

- Both axes can move simultaneously when both are commanded.
- Each axis operates according to the specified feed rate.
- The X and Y axes do not need to reach their target positions simultaneously.
- The resulting movement trajectory is not necessarily a straight line.

This approach avoids the computational overhead associated with coordinated trajectory calculations, such as calculating the combined movement distance using the Pythagorean theorem and determining individual axis velocities through trigonometric relationships.

Instead, each motor operates independently at its commanded feed rate. This simplifies the firmware implementation and allows the motors to operate at their configured movement speeds.

This architecture is appropriate for the intended application, where accurate positioning at the destination coordinates is more important than the trajectory taken between positions.

### Software Motion Interruption

The immediate command-preemption mechanism also allows an ongoing movement to be interrupted by issuing a new command.

For example:

```gcode
G91
G0 X0 Y0
```

The relative positioning mode is selected, followed by a zero-displacement movement command. Under the implemented command-preemption behavior, this replaces the ongoing movement and stops the commanded motion.

This provides a convenient software-based method for interrupting sample movement during manual operation.

**Note:** This functionality is a software motion-interruption mechanism, not a dedicated hardware emergency-stop system.

### Communication Configuration

The communication configuration is:

| Parameter         | Configuration            |
| ----------------- | ------------------------ |
| Controller        | Arduino UNO R3           |
| Interface         | USB Serial               |
| Baud Rate         | 115200                   |
| Command Format    | G-code                   |
| Firmware Language | C++                      |
| G-code Parser     | Custom implementation    |
| Parser Source     | [src/serial_handler.cpp](src/serial_handler.cpp) |

The controller does not implement homing, limit-switch detection, or motor enable/disable commands. Position coordinates are managed through the G-code positioning modes and coordinate reassignment commands.

# 5. Optical Stability Improvement: PCX Lens Implementation

One of the engineering challenges encountered during the development of this system was maintaining stable optical detection during automated sample positioning.

## 5.1 The Problem: Angular Instability and Beam Displacement

Although the worm-gear-based positioning mechanism provides automated sample movement, small angular fluctuations occur during motor-driven positioning.

The angular instability is approximately 0.1°, which is difficult to observe visually.

However, even such a small angular deviation can produce considerable displacement of the reflected laser beam after propagation over the relatively long optical path between the sample and photodiode.

In the original optical configuration, the resulting beam displacement could reach approximately **2.5 mm**.

When the laser spot moved outside the active detection area of the photodiode, the optical signal could no longer be reliably acquired.

This presented a significant challenge for automated measurements because the detector could not consistently collect the reflected beam throughout the sample positioning range.

<p align="center">
    <img src="docs/images/beam_displacement_problem.png" width="85%" alt="Beam displacement caused by mechanical angular instability">
</p>

## 5.2 The Solution: Plano-Convex (PCX) Lens

Rather than replacing the existing mechanical positioning system with a more expensive motion stage, an optical solution was developed and implemented.

A plano-convex (PCX) lens was introduced between the second polarizer and the photodiode.

The photodiode was positioned at the back focal plane of the lens.

For approximately collimated incident beams, the focal-plane displacement caused by a small change in beam direction can be approximated by:

```math
\Delta x \approx f\Delta\theta
```

where:

- $\Delta x$ is the displacement of the focused laser spot.
- $f$ is the focal length of the lens.
- $\Delta\theta$ is the angular deviation of the incoming beam in radians.

By placing the photodiode at the focal plane, the lens significantly reduces the sensitivity of the detected spot position to small angular variations.

<p align="center">
    <img src="docs/images/pcx_lens_optical_solution.png" width="85%" alt="PCX lens focusing principle">
</p>

## 5.3 Experimental Results

The PCX lens implementation successfully resolved the beam-position instability problem.

After introducing the lens, the reflected laser beam remained within the active detection area of the photodiode during automated sample positioning.

This eliminated the detector dropouts previously encountered during sample movement and enabled more reliable automated measurements.

Importantly, this solution improved the performance of the existing mechanical system without requiring replacement of the motorized positioning tracks.

**The PCX lens modification demonstrates how an optical engineering solution can compensate for practical mechanical limitations in an integrated experimental system.**

<p align="center">
    <img src="docs/images/pcx_lens_before_after.png" width="90%" alt="Optical detection before and after PCX lens implementation">
</p>

# 6. Automated Measurement Workflow

The measurement workflow coordinates the measurement system and automated sample positioning system.

The measurement instruments operate together to acquire the magnetic-field-dependent optical response at each sample position. The positioning subsystem moves the sample after the measurement sequence at the current position has been completed.

<p align="center">
    <img src="docs/images/automated_measurement_workflow\.png" width="90%" alt="Automated MOKE measurement workflow">
</p>

The general workflow is:

1. Initialize the PC application and establish communication with the measurement instruments.
2. Establish serial communication with the Arduino UNO R3.
3. Initialize the sample positioning system and establish the starting sample coordinates.
4. Position the sample at the desired X/Y coordinate.
5. Apply or vary the magnetic field using the KEPCO Power Supply.
6. Monitor the applied magnetic field using the Lake Shore 450 Gaussmeter.
7. Acquire the in-phase voltage (X) from the SR830 Lock-In Amplifier.
8. Record the corresponding magnetic-field and optical measurement data.
9. Complete the magnetic-field measurement sequence at the current sample position.
10. Send the next positioning command to the Arduino.
11. Move the sample to the next X/Y coordinate.
12. Repeat the measurement procedure across the selected sample region.

This approach enables automated acquisition of magnetic-field-dependent MOKE measurements at multiple sample locations.

# 7. Hardware and Electrical Documentation

Reproducibility is an important consideration for experimental instrumentation projects.

The following documentation is intended to help users understand the hardware configuration and reproduce the positioning system.

[README/electronics.md](/README/electronics.md)

# 8. Repository Structure

The repository follows the PlatformIO project structure for Arduino firmware development, with an additional `pc/` directory containing the Python application.

```text
Auto-MOKE/
│
├── platformio.ini
│
├── src/
│   ├── config.h
│   ├── joystick.cpp
│   ├── joystick.h
│   ├── main.cpp
│   ├── math_tools.h
│   ├── motor_driver.cpp
│   ├── motor_driver.h
│   ├── serial_handler.cpp
│   └── serial_handler.h
│
├── pc/
│   ├── example_data/
│   ├── command_handler.py
│   ├── config.py
│   ├── config_example.py
│   ├── control_panel.py
│   ├── data_analysis.py
│   ├── instrument_manager.py
│   ├── main.py
│   └── user_interface.py
│
├── include/
├── lib/
├── test/
│
├── README/
│   ├── electronics.md
│   └── hardware/
│
├── README.md
└── LICENSE
```

### Directory Description

| Directory  | Description                                        |
| ---------- | -------------------------------------------------- |
| `src/`     | Arduino firmware written in C++.                   |
| `pc/`      | PC-side Python application and supporting modules. |
| `README/`  | Project documentation, diagrams, and images.       |
| `include/` | PlatformIO directory, currently unused.            |
| `lib/`     | PlatformIO directory, currently unused.            |
| `test/`    | PlatformIO directory, currently unused.            |

The Arduino firmware is compiled using PlatformIO. The Python application runs independently on the PC.

# 9. Installation and Setup

## 9.1 Software Requirements

### PC Application

- Python 3.13
- PyVISA-compatible GPIB interface and VISA backend.
- Compatible GPIB hardware and instrument connections.

### Arduino Firmware

- PlatformIO.
- Arduino UNO R3.
- Arduino framework.

The Arduino firmware uses the Arduino framework and does not require additional third-party Arduino libraries.

## 9.2 Python Dependencies

Install the required Python packages:

```bash
pip install numpy
pip install matplotlib
pip install scikit-learn
pip install pyvisa
pip install pyserial
pip install wakepy
```

or

```bash
pip install -r requirements.txt
```

The dependencies serve the following purposes:

| Package    | Purpose                                                                       |
| ---------- | ----------------------------------------------------------------------------- |
| NumPy      | Numerical calculations and data processing.                                   |
| Matplotlib | Data visualization and plotting.                                              |
| scikit-learn | Numerical calculations and data processing.                                 |
| PyVISA     | Communication with GPIB measurement instruments.                              |
| PySerial   | Communication with Arduino.                                                   |
| Wakepy     | Prevents the computer from entering sleep mode during automated measurements. |

**Note:** Tkinter is included with many standard Python installations, although its availability depends on the operating system and Python distribution. Follow the appropriate installation procedure if it is not available in your environment.

## 9.3 Arduino Firmware Setup

1. Install Visual Studio Code and the PlatformIO extension.
2. Open the project directory in PlatformIO.
3. Connect the Arduino UNO R3 to the computer through USB.
4. Verify the selected Arduino board and upload port in `platformio.ini`.
5. Compile and upload the firmware to the Arduino.

## 9.4 PC Application Setup

1. Connect the Arduino UNO R3 through USB.
2. Connect the GPIB instruments to the computer through a compatible GPIB interface.
3. Configure the instrument addresses and serial communication settings.
4. Configure the application parameters in `pc/config.py`.
5. Launch the application:

```bash
python pc/main.py
```

Refer to the hardware documentation for additional wiring, configuration, and calibration instructions.

---

# 10. Potential Applications and Future Development

The automated MOKE platform provides a foundation for systematic investigation of magnetic materials and their spatially dependent responses.

Potential applications include:

- Spatially resolved magnetic characterization of thin films.
- Magnetic hysteresis measurements at different sample positions.
- Investigation of magnetic-field-dependent behavior.
- Comparison of magnetic responses across different sample regions.
- Automated and repeatable magneto-optical measurements.

Potential future improvements include:

- Automated two-dimensional magnetic response mapping.
- Fully automated magnetic hysteresis measurements at selected sample coordinates.
- Improved positioning calibration and mechanical stability.
- Advanced signal processing and noise reduction.
- Automated experimental data visualization and report generation.
- Integration with additional characterization techniques.

---

# 11. Contributors and Acknowledgments

### Software Development and Automation

**Mile Chen** — Project Owner and Software/Automation Developer

Responsible for the complete software development and implementation of the automated control system, including:

- PC-side Python application and graphical user interface.
- Arduino C++ firmware.
- Custom G-code parser and serial communication.
- Stepper motor control and automated sample positioning.
- GPIB/SCPI instrument communication.
- Automated measurement workflow.
- PCX lens optical stabilization solution.

### Experimental Apparatus Design

**Carter Eckel** — Optical and Experimental Instrumentation

Responsible for the design, development, and physical implementation of the optical MOKE setup and experimental instrumentation arrangement.

### Research Supervision and Project Support

**Professor Dr. Weigang Wang** — Principal Investigator

Provided research supervision, laboratory facilities, and overall project support.

### Acknowledgments

This project represents a collaborative effort combining experimental apparatus development, optical instrumentation, embedded systems, and software-based automation.

# 12. License

This project is currently unlicensed. The licensing terms are under review and will be determined in a future release.

<!-- The licensing model for this repository is currently under evaluation and remains to be determined. Please contact the repository maintainers regarding usage permissions until an official LICENSE file is published. -->

<!-- This project is distributed under the [MIT License](LICENSE). -->

# Contact

For technical questions, research discussions, or potential collaboration opportunities, please feel free to reach out.

**Repository:** https://github.com/buttonbugs/Auto-MOKE

**Project Owner:** Mile Chen

**Email:** miller.chen2006@outlook.com