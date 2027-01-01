# Mathematics Behind My Autonomous Navigation

The following describes the mathematical logic
implemented in the recovered Raspberry Pi
development script.

[Source Code: main22.py](../software/raspberry_pi/main22.py)

The parameters documented here are those 
in the  implementation documented. Some parameters, constants values and variables were fine tuned on the robot and may have been slightly changed in the final deployed version.

## 1. Normalized Positional Error

The robot must determine whether a detected object
lies to its left, right or directly ahead.

I normalized the horizontal position of a target
relative to the centre of the region of interest. I want the system to work regardless of camera aspect so it a range of -1 to +1.
```
$$e_x = \frac{x_c-W/2}{W/2}$$
```
Where:

- x_c is the horizontal centre of the target bounding box.
- W is the width of the region of interest.
- e_x is the normalized horizontal positional error.

Transforms the horizontal position of a plastic piece into
a range of approximately -1 to 1.

- -1 represents the far left.
- 0 represents the centre
- 1 represents the far right.

This can work regardless of camera type!

## 2. Exponential Smoothing

Small changes in predicted target positions can
cause rapidly alternating motor commands.

This is especially problematic on water, where
reflections, robot movement and inconsistent
detections can introduce variability. My goal is to combat the exact scenario that made my original plan for computer vision not work. I got this idea from my time using Unity's Lerp function that I learned about from this [video](https://www.youtube.com/shorts/9ASbyorPO44) which is linear interpolation, but once done in sequence becomes exponential smoothing.

I applied exponential smoothing with this:

$$s_t = \alpha s_{t-1}+(1-\alpha)e_t$$

Where:

- s_t is the updated smoothed value.
- s_(t-1) is the previous smoothed value.
- e_t is the latest measurement.
- alpha is the smoothing coefficient as described in my script.

In the recovered script:

$$\alpha = 0.75$$

All estimates will contains 75% of
the previous smoothed value and 25% of the new
measurement.

Both horizontal positional error and target-area
ratio are smoothed.

This reduces sudden detection changes at the cost
of introducing some response delay.

## 3. Steering Deadband

The robot does not need to turn every time a target
is slightly offset from the centre of the camera.

I introduced a central deadband and an outer
steering threshold. (In the Robot's POV you can see them as the symmetrical vertical lines cutting through the camera)

Using the smoothed positional error:

| Absolute Error | Steering Behaviour |
| --- | --- |
| 0 to 0.16 | No steering correction |
| Above 0.16 to 0.56 | Gentle correction |
| Above 0.56 | Strong correction |

The sign determines whether the correction is
toward the left or right.

This limits unnecessary steering corrections
when the robot is already approximately aligned
with the target.

## 4. Bounding-Box Area Ratio

The robot also needs an estimate of whether to
approach or move away from an object.

Rather than directly measuring physical distance,
the recovered implementation uses the fraction
of the image occupied by the detected bounding box.

$$a = \frac{(x_2-x_1)(y_2-y_1)}{WH}$$

Where W and H represent the width and height
of the region of interest.

The target area ratio is 0.08, with a tolerance
of 0.03.

| Smoothed Area Ratio | Movement |
| --- | --- |
| Below 0.05 | Move forward |
| 0.05 to 0.11 | Stop |
| Above 0.11 | Move backward |

Steering commands take priority over these movement
commands when the target is not sufficiently aligned.

The area ratio is a computationally inexpensive
proximity heuristic, not a calibrated physical
distance measurement.

Its accuracy can be affected by differences in
actual plastic size, shape and orientation.

## 5. Multi-Variable Weighted Target Selection

A major problem with detecting multiple plastic
pieces was deciding which object the robot
should pursue. We also must not wildly switch between targets. I had a special amount of fun making this scoring formula, it is the type of work I commonly do to make video game enemies choose locations in pathfinding!

The recovered code calculates a heuristic score
for each candidate:

$$S=10^6y_2+A+10^5c-6\times10^5j$$

Where:

- y_2 is the lower edge of the bounding box.
- A is its pixel area.
- c is the detection confidence.
- j is its normalized horizontal displacement
  from the previously selected target.

The displacement is calculated as:

$$j = \frac{|x_c-x_{\text{previous}}|}{W}$$

The candidate with the highest eligible score
is, naturally, selected.

The large coefficient attached to the lower edge
prioritizes objects lower in the camera image,
while area and confidence contribute additional
information.

The displacement penalty will always discourage
from abandoning a current target for a
different detection.

These coefficients form a simple hand-tuned heuristic
rather than a trained model.

## 6. Intersection over Union

Multiple predictions nearby often times represented the same
physical plastic object.

To remove redundant overlapping detections,
the recovered script implements non-maximum
suppression using intersection over union.

$$IoU(A,B)=\frac{|A\cap B|}{|A\cup B|}$$

Equivalently:

$$IoU=\frac{A_{\text{intersection}}}
{A_A+A_B-A_{\text{intersection}}}$$

Predictions are sorted by confidence scores.

Lower-confidence predictions that overlap retained
predictions above an IoU threshold of 0.45 are
discarded.

This reduces duplicate target candidates before
target selection. It is a filter to minimize how many times we run target selection.

## 7. Temporal Focused Stabilization

In addition to mathematical smoothing, the recovered
implementation uses several finely tuned simple temporal constraints:

- AI inference every third captured frame.
- Target confirmation before movement decisions.
- Rejects substantial horizontal target jumps
  while tracking.
- Temporary use of the last detection for up to
  eight captured frames after it was last observed.
- Minimum command-hold behaviour to reduce rapid
  steering-command changes.

These mechanisms help balance limited computing
power with the need for consistent navigation.

## Limitations

This is a image-based navigation system.

It does not directly calculate physical distance,
model water currents or implement a complete
dynamic model of the robot.

The surviving implementation demonstrates the
reasoning behind the control architecture, but
the complete final deployed software could not
be recovered.

My future vision is to move past image-based systems towards something without the limitations of light and relying on vision. While it worked for this prototype and was a certain kind of fun, I found its failures after all this finetuning too strong and will explore another way to pilot the robot!
