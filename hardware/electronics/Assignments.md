# Electronics Pin Assignments

The ESP32 DevKit V1 communicates with a TB6612FNG
dual H-bridge motor driver to control the robot's differential
propulsion system.

## Wiring Diagram

![Wiring Diagram](WiringDiagram.png)

## Control Pins

| ESP32 Pin | TB6612FNG Pin | Function |
| --- | --- | --- |
| GPIO 33 | STBY | Motor driver enable/standby |
| GPIO 25 | AIN1 | Motor A direction input 1 |
| GPIO 26 | AIN2 | Motor A direction input 2 |
| GPIO 27 | PWMA | Motor A speed control (PWM) |
| GPIO 14 | BIN1 | Motor B direction input 1 |
| GPIO 12 | BIN2 | Motor B direction input 2 |
| GPIO 13 | PWMB | Motor B speed control (PWM) |

## Power Connections

| Connection | Function |
| --- | --- |
| ESP32 3V3 → VCC | Motor driver logic supply |
| Motor Battery → VM | Motor power supply |
| Common GND | Shared electrical reference |
| USB → ESP32 | Logic power during bench testing |

## Motor Outputs

| TB6612FNG Output | Connected Component |
| --- | --- |
| AO1 and AO2 | Motor A |
| BO1 and BO2 | Motor B |

## Control Architecture

The Raspberry Pi processes camera frames and
generates movement commands based on the position
of detected plastic targets.

These commands are transmitted to the ESP32
through 8-bit serial communication.

The ESP32 translates these commands into motor
direction and speed-control signals through
the TB6612FNG motor driver.

## Pulse Width Modulation (PWM)

PWM allows motor speed to be controlled by
varying the proportion of time a signal is active
during a switching period.

$$D=\frac{t_{\text{on}}}{T}\times100\%$$

Note:

- D is  duty cycle.
- t_on is  signal's active duration.
- T is the total switching period.

This allows propulsion to be adjusted without
requiring a continuously variable supply voltage.

## Documentation Limitations

The wiring diagram represents the documented
motor-control configuration used during bench testing.

The original ESP32 firmware could not be recovered
following the loss of my previous computer.

The surviving Raspberry Pi implementation documents
the high-level navigation and serial-command logic.

[Recovered Raspberry Pi Code](../../software/raspberry_pi/main22.py)