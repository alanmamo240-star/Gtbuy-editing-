# Greenscreen
`python3 gs.py <clip> <out.mp4> rvm_720x960.onnx seg.tflite`

- RobustVideoMatting (ONNX, HF: sentientsai/rvm-mobilenetv3) for a temporally stable matte + decontaminated foreground
- MediaPipe person mask as a gate (removes furniture that touches the body)
- light motion-aware smoothing, pure #00FF00 background, padded to 1080x1920
