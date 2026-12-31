# Vision Process

The robot views its surroundings through a USB FIT0701
camera connected to the Raspberry Pi.

[Camera Specifications](https://www.dfrobot.com/product-2089.html)

The camera was aimed approximately 15 degrees downward
from the horizontal to view the water in front of the
robot.

In the final implementation, each frame was evaluated
through an OpenCV-based preprocessing gate before
being passed for AI analysis.

I put a lot of effort into not wasting Raspberry Pi
computing power on frames that were not promising.

![Robot Point of View](POVexample.png)

The navigation system evaluates the position of the
detected plastic relative to the middle of the
camera's view and uses steering thresholds to
determine how aggressively the robot should turn.

The Raspberry Pi then passes commands to the ESP32.

## Training and Artificial Intelligence

When I started this project, I purposely tried to
avoid using AI at all.

Using OpenCV, I developed a computer vision approach
to identify approximate shapes, but alone it faced
several challenges:

- Falsely detected glare and reflections
- Detected multiple plastic pieces and struggled
  to maintain individual targets
- Missed white plastics easily
- Repeated tuning did not sufficiently resolve
  these issues

To solve this, I moved toward a hybrid system backed
by a convolutional neural network based on YOLOv8
segmentation.

Segmentation allowed the training model to identify
irregular plastic shapes.

Pretrained weights were used to compensate for a
relatively small task-specific dataset.

## Dataset

The training dataset contained 544 images.

224 original hand-annotated images were collected
from point-of-view footage of the robot on the
water and other sources.

The dataset was expanded through augmentation,
including rotation, stretching and brightness
adjustment, using Roboflow.

![Dataset Samples](dataset_Sample.png)

## Model Performance

The model was trained for 150 epochs with GPU
acceleration on an RTX 4060.

Model performance was evaluated using precision,
recall, F1-score and mean average precision.

Precision was prioritized over maximum recall
because false positives are particularly disruptive
in autonomous navigation systems operating in
reflective water environments.

The resulting segmentation model achieved a mask
mAP@0.5 of 0.872, indicating strong segmentation
performance at an intersection-over-union threshold
of 0.5.

The F1-confidence analysis revealed a peak F1-score
of approximately 0.84 at a confidence threshold
of 0.60, which was selected as the operational
threshold for the final robot implementation.

Precision-recall analysis demonstrated that the
model maintained precision above 0.9 up to a recall
of approximately 0.75.

These metrics describe the evaluated training-stage
model and should not be interpreted as direct
measurements of the robot's field performance.

![Precision-Recall Curve](PRcurve.png)

![Training Summary](AI_train_summary.png)

## Model Optimization and Deployment

Running computer vision onboard the Raspberry Pi
required several optimization iterations, including
model conversion, TensorFlow Lite deployment and
reduced inference frequency.

Although the original model was trained for
segmentation, the surviving Raspberry Pi code uses
bounding boxes for target positioning and steering.

[Recovered Raspberry Pi Code](../raspberry_pi/main22.py)

The surviving script expects a detection output
with shape (1, 5, 8400), containing bounding-box
coordinates and detection confidence.

It does not contain segmentation-mask decoding logic
or the final OpenCV shape-based preprocessing gate.

The precise output architecture of the final optimized
model cannot be independently verified because the
final model file and corresponding implementation
were lost with my previous computer.

## Version Clarification

| Feature | Recovered Development Code | Final Implementation |
| --- | --- | --- |
| Confidence threshold | 0.35 | 0.60 |
| Target representation | Bounding boxes | Optimized detection pipeline |
| OpenCV shape-based gate | Not present in surviving script | Present |
| Onboard inference | TensorFlow Lite | Optimized onboard inference |

The recovered script is included to demonstrate
my autonomous navigation and targeting logic.

[Mathematical Explanation](../../docs/control_mathematics.md)
