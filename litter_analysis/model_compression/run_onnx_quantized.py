import onnxruntime as ort
import onnxruntime_extensions as ore

model_path = "models/yolo_taco_model_quantized.onnx"

session_options = ort.SessionOptions()

providers = ort.get_available_providers()

print(providers)

session = ort.InferenceSession(model_path, sess_options=session_options, providers=providers)
