from onnxruntime.quantization import quantize_dynamic, QuantType

quantize_dynamic(
    model_input="models/yolo_taco_model.onnx",
    model_output="models/yolo_taco_model_quantized.onnx",
    weight_type=QuantType.QUInt8
)