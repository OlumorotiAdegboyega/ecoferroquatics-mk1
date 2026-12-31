# ECOFERROQUATICS MK-1

AI-Powered Ferrofluid Robot for Selective Plastic Removal

![Robot Visual](media/hero.jpg)

## Overview

Ecoferroquatics Mk-1 is an autonomous aquatic robot
designed to detect and remove plastic from water.

The robot utilizes AI-based computer vision, combined
with a custom ferrofluid and magnetic drum system,
to selectively capture plastic pollutants.

The goal is to create a smarter alternative to
traditional cleanup methods, such as nets, skimmers
and filters.

### Key Results

- Recovered 280 of 540 deliberately introduced plastic pieces
- 51.85% overall recovery efficiency in controlled trials
- 10.37 pieces recovered per minute across all polymer types
- 1.73 pieces per minute per polymer type, on average
- Outperformed the manual baseline on the smallest size class

## Problem

Current plastic cleanup methods are often non-selective.

Nets, skimmers and filters can clog, struggle to
recover smaller plastic pollutants efficiently, and
potentially disturb or inadvertently collect wildlife.

These limitations motivated me to investigate a more
selective and autonomous plastic remediation approach.

## Solution

My project uses computer vision to detect floating
plastic in real time and guide an aquatic robot
toward the target.

A custom hydrophobic ferrofluid interacts with
plastic surfaces, and a magnetic drum helps recover
the adhered material.

Ferrofluid is a suspension of magnetic nanoparticles
in a carrier fluid. My ferrofluid uses cooking oil
as a carrier to take advantage of its non-polar
properties.

## How It Works

### Artificial Intelligence

- Detects plastic objects on the water surface
- Uses onboard computer vision for navigation and targeting
- Combines target detection with autonomous steering logic

[Vision and AI Documentation](software/vision+ai/README.md)

[Recovered Raspberry Pi Code](software/raspberry_pi/main22.py)

[Control Mathematics](docs/control_mathematics.md)

### Mechanical System and Architecture

- Floating robotic platform
- Rotating magnetic drum for recovery
- Double-decked system
- Paddle-based propulsion

[Hardware and CAD Designs](hardware/README.md)

### Plastic Remediation

This system is the backbone of how plastic pieces
interact with ferrofluid and are subsequently
recovered from the water by the magnetic collection
mechanism.

![Magnetic Collection Mechanism](hardware/drum.jpg)

### Electronics

- Electronics stowed on the upper deck above water
- Raspberry Pi 4B for vision and high-level control
- ESP32 for motor-command handling
- TB6612FNG motor driver
- Battery-powered mobile platform

![System Architecture](hardware/arch.jpg)

### Ferrofluid Chemistry

- Custom oil-based ferrofluid containing magnetite particles
- Designed to interact with hydrophobic plastic surfaces
- Investigated through experimentation and prototype testing

## Results

In nine controlled three-minute trials, ECOFERROQUATICS
Mk-1 recovered 280 out of 540 deployed plastic pieces.

| Plastic Size | Robot Efficiency | Manual Baseline |
| --- | ---: | ---: |
| Macroplastic | 71.67% | 98.33% |
| Mesoplastic | 54.44% | 85.56% |
| Microplastic | 29.44% | 21.11% |
| Overall | 51.85% | 68.33% |

The robot demonstrated improved recovery relative
to the manual baseline for the smallest tested
particle class, although its overall efficiency
remained lower.

A blocked two-way ANOVA identified statistically
significant effects of plastic size and polymer
type on recovery efficiency.

![Results Graph](experiments/graphs.png)

[Experimental Methodology and Statistical Analysis](experiments/README.md)

## Media

![Robot Prototype](media/robot.jpg)

- [Sample Video](https://www.youtube.com/watch?v=6Y_gKKuMHug)
- [Explanation Video](https://www.youtube.com/watch?v=lcMyvF_FRY8)

## Challenges

- Buoyancy and balance required repeated tuning.
- Glare and reflections affected vision performance.
- Onboard computing constraints required optimization.
- Ferrofluid containment remains an important
  engineering and environmental consideration.

## Limitations

Real-world water conditions may reduce performance
compared with controlled testing.

The project investigates selective remediation, but
additional testing is required to validate
environmental safety and wildlife interaction
under realistic conditions.

## Future Work

- Expand testing into less controlled aquatic environments
- Further validate environmental safety and ferrofluid containment
- Investigate swarm behaviour robotics
- Explore subsurface aquatic designs

![Development Pipeline](media/plan.jpg)

## Tech Stack

- Python
- OpenCV
- TensorFlow Lite
- YOLOv8
- Raspberry Pi 4B
- C/C++
- TB6612FNG motor driver
- ESP32
- Custom ferrofluid formulation

![Tech Stack](media/stack.jpg)

## Source Code Availability

Following the loss of my previous computer, I was
unable to recover the complete final software used
on the robot.

The surviving Raspberry Pi script, main22.py, is
an earlier development version demonstrating the
navigation and targeting architecture.

The final implementation used a confidence threshold
of 0.60 and retained an OpenCV-based preprocessing
gate.

The recovered script uses a confidence threshold
of 0.35 and a bounding-box-based model interface.

The ESP32 firmware and trained model weights could
not be recovered. The surviving code is provided for
technical reference and is not presented as a
complete independently runnable deployment.

The physical prototype, recorded demonstrations,
CAD designs, experimental data and AI training
results survive.

## Repository Structure

- [Documentation](docs/README.md)
- [Software](software/)
- [Hardware and CAD](hardware/README.md)
- [Experiments](experiments/README.md)
- [Project Media](media/)
- [Ferrofluid Chemistry and Development](chemistry/README.md)
- [Final Formulation and Preparation](chemistry/Formulation.md)
