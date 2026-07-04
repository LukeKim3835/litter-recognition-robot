# Inference on the Raspberry Pi vs Cloud Deployment: Analysis
Analysis on whether inference should be performed on-premise (on the Raspberry Pi) or if the video should be uploaded to the cloud (AWS) on which the inference will be ran.

## Latency
### Raspberry Pi (on-device inference):
With on-device inference, there is no network delay, as the model runs locally. This leads to faster response times, especially for time-critical applications like controlling robotic arms.
- Advantage: Real-time control over the robotic arms with low latency.
- Disadvantage: The Raspberry Pi may struggle to run complex deep learning models efficiently due to limited computational power, which could slow down inference.

### Cloud (AWS inference):
Cloud inference typically introduces latency due to the time it takes to send the data (frames of the live video feed) to the cloud, process it, and send back the results (commands).
Depending on the connection, this delay could be significant.
- Advantage: With AWS, high-performance GPUs or TPUs can be used for much faster inference, which may handle more complex models in less time (processing-wise).
- Disadvantage: Latency from data transfer may affect real-time responsiveness, which is crucial for robotic control (however the robot does not necessarily need to receive controls at a rapid rate).

## Power Consumption
Power consumption is an important factor because the robot will have a limited power supply whilst operating on real roadsides (smart motorways).
### Raspberry Pi (on-device inference):
Performing inference on the Raspberry Pi may increase power consumption, but it is still likely more power-efficient than constantly sending data to the cloud and waiting for responses.
### Cloud (AWS inference):
The computational burden is offloaded to the cloud, but the Pi will still consume power for networking and control of the robotic arms.

## Model Size and Complexity
### Raspberry Pi (on-device inference):
- The Raspberry Pi has limited resources (RAM, CPU, and potentially GPU via hardware accelerators like Coral USB or Movidius Neural Compute Stick).
- If the model is large or requires significant computation, it might be difficult to run efficiently on the Pi. 
- The model would need optimising (pruning, quantization, etc.) to fit within its limitations, however this is something we would aim for anyway.
### Cloud (AWS inference):
- In the cloud, you can deploy larger, more complex models without worrying about resource constraints.
- AWS offers powerful instances (like EC2 with GPUs) that can handle even very large models.

## Cost
### Raspberry Pi (on-device inference):
- Once the hardware is set up, local inference incurs no ongoing cost other than the electricity usage.
- The hardware may be more expensive if, e.g., hardware accelerators are needed.
### Cloud (AWS inference):
- AWS charges based on usage, so frequent inference over time can lead to significant costs, particularly if a high-performance instance is needed for continuous inference. 
- There are also costs for data transfer, especially when working with video streams, which can be large.

## Network Dependency
### Raspberry Pi (on-device inference):
- On-device inference doesn’t rely on an internet connection.
- It is more robust in areas with poor or unreliable connectivity.
### Cloud (AWS inference):
- A stable internet connection is needed for cloud inference.
- In areas with poor connectivity, network outages could cause the system to fail or experience long delays.

## Security and Privacy
### Raspberry Pi (on-device inference):
- Data stays on the device, reducing potential exposure to privacy or security risks.
- If sensitive data (e.g., location of litter is a stretch goal) is involved, this could be an important factor.
### Cloud (AWS inference):
- Streaming data to the cloud for processing introduces potential privacy and security risks, especially if the video feed is not properly secured during transmission.

## Scalability
### Raspberry Pi:
- Scaling on-device inference might require deploying multiple Pis or upgrading hardware, which could become complex and expensive.
### Cloud:
- Cloud services offer excellent scalability. You can easily scale the infrastructure (more powerful instances, additional servers) based on the demand. 

## Hybrid Approach
A dual-mode inference system could be used to take advantage of the increased computation, whilst removing the connectivity issues that would prevent the robot from functioning.
A hybrid approach would have the following requirements:
### Network Signal Monitoring
- The strength of the internet signal on the Raspberry Pi can be periodically monitored. This can be done using simple commands in Linux (e.g., iwconfig for Wi-Fi signal strength) or by using a library that interfaces with the networking hardware.
- Set a threshold signal strength value (or use a latency-based threshold) to decide when to switch between local and cloud inference.
### Two Versions of the Model
Lightweight Model (for Raspberry Pi):
- A smaller, less computationally expensive version of the litter detection model.
- Techniques like model quantization, pruning, or using a simpler architecture (e.g., MobileNet or Tiny YOLO) would help reduce the resource requirements.
- This model will handle inference when the internet signal is weak or absent. It may sacrifice some accuracy but will be fast enough to run locally on the Pi.
Full Model (for AWS):
- The more powerful and likely more accurate version of the model would run on AWS when the connection is strong.
- This model can be more complex and utilize cloud resources for better performance and higher accuracy.
### Adaptive Inference System
Signal-Based Decision:
- Based on the monitored signal strength, a decision-making system that decides which model to use:
  - Weak signal: Use the lightweight model on the Pi.
  - Strong signal: Send the frame to AWS for inference using the more powerful model.
Fallback Mechanism:
In cases where the internet strength fluctuates mid-operation, the system could be designed to fall back to local inference.
For example, if the cloud inference request fails or times out, the Raspberry Pi can immediately switch to running the lightweight model to ensure continuity.
### Optimisation
Model Compression: Compress the lightweight model to fit within the computational limits of the Pi. Techniques like distillation (training a smaller model to mimic a larger one) can be helpful to retain as much accuracy as possible.
Frame Skipping: If computation is expensive on the Pi, frames could be skipped or the frame rate reduced for local inference. This reduces the load while maintaining functionality.

Pruning: Remove unimportant parameters from the neural network, enhancing efficiency without significantly compromising performance.
Quantisation: Approximate the neural network that uses floating-point numbers by a neural network of low bit width numbers. This dramatically reduces both the memory requirement and computational cost of using neural networks.
### Handling Latency with AWS:
Pre-processing on the Pi: Even when offloading inference to AWS, the frame can be pre-processed locally on the Pi to reduce the amount of data sent to the cloud. E.g., cropping or resizing the image before transmission to reduce the bandwidth required.

Asynchronous Requests: To avoid delays in processing robotic commands, the cloud inference requests can be asynchronous (continue with Pi-based processing while waiting for a cloud result).


## Conclusion
In conclusion, a hybrid approach would be the ideal approach as it combines the benefits of both methods. That being said, the drawbacks will also be combined, however some of these are not relevant to our project. Here is a breakdown of the combination:
- Latency: This is dealt with by switching to local on-premise inference.
- Power Consumption: Cloud deployment would likely use less consumption locally, so this mostly resolves this issue. However, if the robot has a bad connection for an extended period of time this is still an important factor to consider.
- Model Size and Complexity: The model we will be using should not be too complex and has been achieved multiple times before (we will be rebuilding it ourselves, but the size and complexity should not be too large). Additionally, cloud deployment will deal with this issue.
- Cost: Hybrid is most likely more expensive than either method as it combines the costs together. Hence, if this is something that's important (which it shouldn't be in our case given we are making a proof of concept and therefore won't be paying as much) then it should be considered heavily.
- Network Dependency: The hybrid approach deals with this issue by switching to local on-premise inference.
- Security and Privacy: This will be irrelevant to our project as the images of litter are not private. The stretch goal of storing the locations (which we likely won't do) may be private, however this would not be sent to AWS.
- Scalability: By using the hybrid approach we gain the benefit of AWS scalability (when local inference is used this brings up the issue of scalability again, but should not be relevant to our project as scalability likely isn't a concern for simply using a video feed).

## Resources
Feasibility: https://www.quora.com/Is-it-possible-and-worth-it-to-run-deep-learning-training-on-a-Raspberry-Pi

Quantisation: https://medium.com/@joel_34050/quantization-in-deep-learning-478417eab72b

Pruning: https://www.datature.io/blog/a-comprehensive-guide-to-neural-network-model-pruning

Cloud Inference: https://research.aimultiple.com/cloud-inference/

Cloud vs On-Premise Inference: https://www.determined.ai/blog/cloud-v-onprem

Cloud vs On-Premise Inference: https://medium.com/@markpalatucci/deep-learning-in-the-cloud-vs-on-premises-machines-d9707ddfec22
