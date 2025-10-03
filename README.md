# Stepper Motor Control Package for ROS2

An educational ROS2 package designed to teach fundamental publish/subscribe patterns through hands-on stepper motor control.

## Educational Objectives

This package helps students learn:
- **ROS2 Publishers**: Creating and using nodes that publish messages
- **ROS2 Subscribers**: Creating and using nodes that subscribe to topics
- **Message Passing**: Understanding how nodes communicate via topics
- **Hardware Integration**: Interfacing ROS2 with real hardware via serial communication
- **Launch Files**: Automating multi-node system startup
- **Configuration Management**: Using YAML files for parameters

## Table of Contents

- [System Architecture](#system-architecture)
- [Hardware Requirements](#hardware-requirements)
- [Software Requirements](#software-requirements)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage](#usage)
- [Architecture Details](#architecture-details)
- [Troubleshooting](#troubleshooting)
- [Student Exercises](#student-exercises)

## System Architecture

```
┌─────────────────────┐
│  Motor Commander    │  ← Interactive CLI (Publisher)
│   motor_commander   │
└──────────┬──────────┘
           │
           │ publishes Float32
           │ on 'motor_angle' topic
           ▼
    [ ROS2 Middleware ]
           │
           │ subscribes
           ▼
┌──────────────────────┐
│   Serial Bridge      │  ← ROS2-to-Hardware Bridge (Subscriber)
│   serial_bridge      │
└──────────┬───────────┘
           │
           │ Serial: "A<angle>\n"
           │ USB Connection
           ▼
┌──────────────────────┐
│  Teensy 4.1          │  ← Microcontroller
│  stepper_control.ino │
└──────────┬───────────┘
           │
           │ STEP/DIR signals
           ▼
┌──────────────────────┐
│  Microstep Driver    │  ← Motor Driver
└──────────┬───────────┘
           │
           ▼
    [ Stepper Motor ]
```

### Key Concepts

- **Unidirectional Communication**: PC → Teensy (no feedback loop)
- **Absolute Positioning**: Commands specify target angle (0-360°)
- **Safety**: Velocity limiting prevents mechanical damage
- **Modularity**: Clean separation between ROS2 logic and hardware interface

## Hardware Requirements

### Essential Components

1. **PC with USB port** running Linux (Ubuntu recommended)
2. **Teensy 4.1 Microcontroller** (or compatible Arduino)
3. **Microstep Stepper Driver** (e.g., DRV8825, A4988, TMC2208)
4. **Stepper Motor** (typically NEMA 17 or NEMA 23)
5. **Power Supply** appropriate for your motor (check motor specifications)
6. **USB Cable** (micro-USB or USB-C for Teensy)

### Wiring Connections

**Teensy → Driver:**
- Pin 2 → STEP
- Pin 3 → DIR
- Pin 4 → EN (Enable)
- GND → GND

**Driver → Motor:**
- A+, A- → Coil A
- B+, B- → Coil B

**Power:**
- Driver VDD → 3.3V or 5V (check driver spec)
- Driver VMOT → Motor power supply (e.g., 12V, 24V)
- All grounds connected

## Software Requirements

### ROS2 Distribution

- **Supported**: Humble Hawksbill, Iron Irwini, or newer
- **OS**: Ubuntu 22.04 (Humble) or Ubuntu 24.04 (Jazzy)

### Python Dependencies

```bash
sudo apt install python3-serial python3-yaml
```

### Arduino IDE Setup

1. Install Arduino IDE 1.8.x or 2.x
2. Install Teensyduino addon: https://www.pjrc