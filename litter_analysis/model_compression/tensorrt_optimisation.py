import tensorrt as trt
import onnx

def convert_onnx_to_tensorrt(onnx_model_path, engine_path):
    logger = trt.Logger(trt.Logger.WARNING)
    builder = trt.Builder(logger)
    network = builder.create_network(1 << int(trt.NetworkDefinitionCreationFlag.EXPLICIT_BATCH))
    parser = trt.OnnxParser(network, logger)
    
    with open(onnx_model_path, 'rb') as model:
        parser.parse(model.read())
    
    config = builder.create_builder_config()
    config.max_workspace_size = 1 << 28  # 256MiB
    config.set_flag(trt.BuilderFlag.FP16)  # Use FP16 precision
    
    engine = builder.build_engine(network, config)
    
    with open(engine_path, 'wb') as f:
        f.write(engine.serialize())

convert_onnx_to_tensorrt("models/yolo_taco_model_quantized.onnx", "models/yolo_taco_model_quantized.engine")