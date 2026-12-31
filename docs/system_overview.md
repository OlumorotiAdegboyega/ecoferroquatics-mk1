# System Overview

## High-Level Flow

1. Camera captures a frame.
2. OpenCV preprocessing evaluates promising frames
   in the final implementation.
3. AI identifies plastic objects.
4. Target position and apparent size guide movement.
5. The robot navigates toward the selected target.
6. Ferrofluid interacts with the plastic.
7. The magnetic drum assists recovery.
8. Plastic is collected on the platform.

## Subsystems

### Vision System

- USB camera
- OpenCV preprocessing
- YOLOv8 model trained on a custom annotated dataset
- Optimized onboard inference

[Vision and AI Documentation](../software/vision+ai/README.md)

### Control System

- Raspberry Pi: high-level decisions, AI inference
  and movement-command generation
- ESP32: interpretation of movement commands
- TB6612FNG: motor control

[Recovered Control Code](../software/raspberry_pi/main22.py)

[Control Mathematics](control_mathematics.md)

### Mechanical System

- Floating chassis
- Double-decked architecture
- Magnetic recovery drum
- Paddle-based propulsion

[Mechanical Designs](../hardware/README.md)

### Chemical System

- Custom oil-based ferrofluid formulation
- Interaction with hydrophobic plastic surfaces
- Magnetic recovery of ferrofluid-associated plastic

## System Architecture

![System Architecture](../hardware/arch.jpg)

## Documentation Status

This overview describes the constructed MK-1 prototype.

The surviving Raspberry Pi code represents an earlier
development version. The final ESP32 firmware and
trained AI model were not recovered.
