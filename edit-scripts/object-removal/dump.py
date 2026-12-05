"""Decode the clip at 720x960 and run RVM once: saves frames (uint8) + alpha (uint8) for later passes."""
import subprocess, sys, numpy as np, onnxruntime as ort
SRC, MODEL = sys.argv[1], sys.argv[2]; w, h = 720, 960
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-vf", f"scale={w}:{h}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
sess = ort.InferenceSession(MODEL, providers=["CPUExecutionProvider"]); names = [i.name for i in sess.get_inputs()]
rec = [np.zeros(i.shape, np.float32) for i in sess.get_inputs()[1:]]; A = np.zeros(F.shape[:3], np.uint8); FG = np.zeros_like(F)
def step(img):
    global rec
    out = sess.run(None, dict(zip(names, [(img.astype(np.float32) / 255).transpose(2, 0, 1)[None]] + rec))); rec = out[2:6]
    return out[0][0].transpose(1, 2, 0), out[1][0, 0]
for _ in range(12): step(F[0])
for i, img in enumerate(F):
    fg, a = step(img); A[i] = (np.clip(a, 0, 1) * 255).astype(np.uint8); FG[i] = (np.clip(fg, 0, 1) * 255).astype(np.uint8)
np.save("frames.npy", F); np.save("alpha.npy", A); np.save("fgr.npy", FG); print(F.shape)
