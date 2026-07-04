# Method

The Onnx Runtime is an inference engine for ONNX models. 
ONNX models are a popular intermediate representation for machine learning models, that can be imported and exported by many popular machine learning frameworks.

We converted our finetuned YOLO model to an ONNX model to exploit the hardware acceleration capabilities of the Onnx Runtime.

# Results

We ran inference across 100 individual images. The results are as follows.

| Model       | total_seconds         | avg_seconds            |
|-------------|-----------------------|------------------------|
| Base Model  | 125.89873743057251   | 1.2589873743057252     |
| Onnx Model  | 65.50060844421387    | 0.6550060844421387     |

These benchmarks were generated on our Raspberry Pi, using the `benchmark_generation.py` script. This script can be run on any different edge device to compare the performance of various different models.
