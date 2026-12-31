# Electronics and Control Architecture

## Raspberry Pi 4B

The Raspberry Pi 4B was purchased online and serves
as the primary computing unit of ECOFERROQUATICS.

It is responsible for processing camera footage,
running the AI model, selecting plastic targets
and generating movement commands.

## Raspberry Pi Power Supply

The Raspberry Pi is powered by a household USB
power bank that I already owned.

I previously experienced unexpected shutdowns and
data corruption on another Raspberry Pi due to
unreliable power delivery.

Because of this experience, I prioritized a stable
and independent power supply for the Raspberry Pi
rather than powering it directly from the motor
battery.

The exact specifications of the power bank could
not be recovered, as it was purchased several
years before this project.

## ESP32

The Raspberry Pi powers the ESP32 through a USB
connection, which also provides serial communication
between the two devices.

The ESP32 is responsible for low-level motor control.

After interpreting predictions from the AI model,
the Raspberry Pi transmits single-byte movement
commands to the ESP32.

This separates computationally intensive computer
vision from the lower-level control of the motors.

## TB6612FNG Motor Driver

The TB6612FNG dual H-bridge motor driver allows
the ESP32 to independently control the speed
and direction of two DC motors.

This enables differential steering, allowing
the robot to change direction by varying the
movement of its two propulsion motors.

The ESP32 provides direction and PWM signals
to the motor driver, which controls the power
delivered to the motors.

[Pin Assignments and Wiring Diagram](PinAssignments.md)

## Motor Battery

The propulsion motors are powered by a separate
7.4 V, 6 Ah, two-cell LiPo battery purchased online.

This provides an independent power source for
the motor subsystem.

The computing and propulsion systems therefore
have separate power supplies, while their
control electronics share a common ground.

## Power and Communication Architecture

The system can be divided into two main pathways:

### Computing and Communication

Power Bank >to> Raspberry Pi >to> ESP32

### Propulsion

LiPo Battery >to> TB6612FNG >to> DC Motors

The ESP32 connects these pathways by transmitting
control signals to the motor driver.

![Wiring Diagram](WiringDiagram.png)

## Design Reflection

When designing ECOFERROQUATICS MK-1, I believed
that passing motor commands to a continuously
operating ESP32 with simpler code would be preferable to controlling
the motors directly from the Raspberry Pi.

I was concerned that the computational effects
of running AI scanning and inference could cause the Raspberry
Pi to become temporarily unresponsive.

My assumption was wrong, separating the processors does not
automatically guarantee reliable motor control
if communication is interrupted.

A more robust implementation would incorporate
communication timeouts and fail-safe behaviour.

Through conversations with engineers and researchers
following the development of MK-1, I also came to
recognize opportunities to improve the power
distribution architecture.

Although using two independent power sources
addressed my immediate concerns, a future design
could consolidate power distribution through
appropriately regulated and protected power rails.

I was knowledgeable when I started this project,
yet still far from an expert. Much of what I learned
came from physically building, testing and debugging
the system.

These lessons are going to influence the
development of ECOFERROQUATICS MK-2.

### Documentation Availability

The original ESP32 firmware could not be recovered
following the loss of my previous computer. Its script was simple and it just took the 8-bit commands from the Pi and read them to direct power to the correct motors.

The surviving Raspberry Pi code, wiring diagram
and pin assignments document the architecture
and communication logic of the system.

- [Pin Assignments](PinAssignments.md)
- [Recovered Raspberry Pi Code](../../software/raspberry_pi/main22.py)
- [Control Mathematics](../../docs/control_mathematics.md)
