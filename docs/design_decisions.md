# Design Decisions

## Collection System: Ferrofluid vs Mechanical Collection

Why investigate ferrofluid instead of nets or filters?

- Enables interaction with hydrophobic plastic surfaces.
- Avoids requiring large-volume water intake.
- Provides a potential method for capturing smaller particles.
- Supports development of selective collection approaches.

### Tradeoffs

- Requires an effective ferrofluid containment strategy.
- Performance may vary with polymer type, surface
  coatings and particle size.
- Environmental safety requires further validation.

## Collection System: Permanent Magnets vs Electromagnets

### Choice

Permanent magnets.

### Reason

- Lower power consumption
- Simpler integration
- Fewer potential electrical failure points
- Continuous magnetic field without an additional
  control system

### Tradeoffs

- Less dynamic control compared with electromagnets

## Piloting: Onboard AI vs Remote Processing

### Choice

Onboard processing using the Raspberry Pi.

### Reason

- Real-time response
- No reliance on external network connectivity
- Enables autonomous operation

### Tradeoffs

- Limited onboard computing power
- Required optimization through TensorFlow Lite,
  frame skipping and other processing reductions

## Piloting: Traditional Computer Vision vs AI

### Choice

A hybrid computer vision approach.

### Reason

Traditional shape-based computer vision was
particularly sensitive to glare and reflections
on water.

Training an AI model improved the system's ability
to distinguish promising plastic targets from
its surroundings.

The final preprocessing gate was retained to reduce
unnecessary inference.

### Tradeoffs

- Additional training and dataset preparation
- Greater computational requirements
- Performance depends on the diversity of training data

## Movement: Paddles vs Thrusters and Propellers

### Choice

Paddles.

### Reason

- Faster iteration and testing
- Simpler mechanical debugging
- Avoids introducing submerged propellers into
  this prototype's collection environment

### Tradeoffs

- Poor containment in the prototype design
- Limited suitability for less controlled water conditions
- Requires further mechanical development

## Supporting Documentation

- [Control Mathematics](control_mathematics.md)
- [System Overview](system_overview.md)
- [Experiments](../experiments/README.md)
