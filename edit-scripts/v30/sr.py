import onnxruntime as ort, numpy as np, cv2, subprocess, json, sys, os
ESR = "/tmp/claude-0/-home-user-Gtbuy-editing-/499d4040-da55-5886-af69-febbdd1532ae/scratchpad/esr/dyn.onnx"
o = ort.SessionOptions(); o.intra_op_num_threads = 4; s = ort.InferenceSession(ESR, o)
W, H = 1080, 1920
SEGS = json.load(open("tl.json"))["segs"]
for k, (a, b) in enumerate(SEGS):
    out = f"seg_{k:02d}.mkv"
    if os.path.exists(out): continue
    n = int(round((b - a) * 30))
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-i", "src.mov", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "8", "-pix_fmt", "yuv444p", out + ".part.mkv"], stdin=subprocess.PIPE)
    for i in range(n):
        bb = dec.stdout.read(720 * 1280 * 3)
        if len(bb) < 720 * 1280 * 3: break
        f = np.frombuffer(bb, np.uint8).reshape(1280, 720, 3)
        y = s.run(None, {"image": (f.astype(np.float32) / 255).transpose(2, 0, 1)[None]})[0][0].transpose(1, 2, 0)
        up = cv2.resize(np.clip(y * 255, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
        lz = cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
        enc.stdin.write(np.clip(0.8 * up + 0.2 * lz, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait(); dec.wait(); os.rename(out + ".part.mkv", out); print("seg", k, n, flush=True)
print("ALL DONE")
