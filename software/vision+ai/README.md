# Vision Proccess

The robot views through a USB FIT0701 Camera (https://www.dfrobot.com/product-2089.html) bought online. The camera is plugged into the Raspberry Pi. I have its aimed down at 15 degree angle from the horizontal to view the water infront of the robot. It passes each frame it sees to the camera. Then the python code runs a basic computer vision model to see if the frame is worth using to pilot. I put alot of effort in not wasting Raspberry Pi compute power on frames that aren't promising.

Then the frame is passed to the AI model for analysis. see POVexample.png. Here the model estimates the centre of mass for each plastic piece and estimates its distance away from the middle point of the camera, using that distance and the threshold lines marked in the cameras view, it passess commands to the ESP32 discussing how harsh the turns should be to make sure that the plastic particle is lined up then it moves forward towards the particle.

*Code for this is seen at [ecoferroquatics-mk1/software/raspberry_pi/main22.py](https://github.com/OlumorotiAdegboyega/ecoferroquatics-mk1/software/raspberry_pi/main22.py)*

# Training and Artificial Intelligence

When I started this project I purposely tried to avoid using AI at all. 

Using OpenCV I fined tuned a computer vision model to identify rough shapes but alone it faced:
- Falsely detected glare
- Detected lots of plastic and failed to focus on targets
- Missed white plastics easily
- Many Tuning attempts happened, but nothing substantial

To solve this I moved to use that and back it up, A convolutional neural network based on a YOLOv8 segmentation model was trained and used masks to locate the centre of mass of targets.

A Yolov8 model is fast, lightweight, and segment-based, enabling it to identify irregular shapes. Pretrained weights were used to compensate for a relatively small task-specific dataset.

## Dataset
The model was trained on 544 images:
224 hand-annotated images were taken from POV video footage of the robot on the water and other sources.
The images were replicated, rotated, stretched and brightened to expand the dataset. The dataset was created in Roboflow.
and train the model for diverse situations.
*See dataset_Sample.png*

## Model Performance
The model was trained for 150 epochs with GPU acceleration on an RTX 4060. Model performance was validated on a test set after training, and the best-performing model was chosen and used!

Model performance was evaluated using precision, recall, F1-score, and mean Average Precision (mAP@0.5). Precision was prioritized over recall to minimize false positives, which are particularly disruptive in robotic navigation systems operating in reflective water environments.
*See PRcurve.png*

The resulting model achieved a mask mAP@0.5 of 0.872, indicating strong segmentation accuracy. The F1–confidence analysis revealed a peak F1-score of approximately 0.84 at a confidence threshold of 0.60, which was selected as the operational threshold for deployment.
*See AI_train_summary.png*


