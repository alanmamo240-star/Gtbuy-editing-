"""Stable green screen: RobustVideoMatting (recurrent, temporally consistent) on the clip, decontaminated foreground over
pure chroma green, small-speck cleanup + light temporal smoothing, padded to 1080x1920."""
import subprocess, sys, numpy as np, cv2, onnxruntime as ort
SRC, OUT, MODEL = sys.argv[1], sys.argv[2], sys.argv[3]
w, h = 720, 960; W, H = 1080, 1920; GREEN = np.array([0, 255, 0], np.float32) / 255
sess = ort.InferenceSession(MODEL, providers=["CPUExecutionProvider"])
names = [i.name for i in sess.get_inputs()]
rec = [np.zeros(i.shape, np.float32) for i in sess.get_inputs()[1:]]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-vf", f"scale={w}:{h}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3); print("frames", len(F), flush=True)
def step(img):
    global rec
    x = (img.astype(np.float32) / 255).transpose(2, 0, 1)[None]
    out = sess.run(None, dict(zip(names, [x] + rec)))
    rec = out[2:6]; return out[0][0].transpose(1, 2, 0), out[1][0, 0]
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=sys.argv[4]),
      running_mode=vision.RunningMode.VIDEO, output_confidence_masks=True))
def person(img, i):                                   # second opinion: semantic person mask, dilated, used as a gate
    r = seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(img)), int(i * 1000 / 24.9))
    p = 1 - cv2.resize(r.confidence_masks[0].numpy_view(), (w, h))
    p = (p > 0.5).astype(np.uint8); p = cv2.dilate(p, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    return cv2.GaussianBlur(p.astype(np.float32), (0, 0), 3)
for _ in range(12): step(F[0])                        # warm up the recurrent state on the first frame
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "299/12", "-i", "-",
                        "-i", SRC, "-map", "0:v", "-map", "1:a:0", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
prev = None; s = W / w; ph = int(h * s)
for i, img in enumerate(F):
    fgr, pha = step(img)
    pha = np.clip((pha - 0.04) / 0.92, 0, 1) * np.clip(person(img, i) * 1.2, 0, 1)
    n, lab, st, _ = cv2.connectedComponentsWithStats((pha > 0.5).astype(np.uint8))      # keep the person, drop specks
    if n > 1:
        keep = np.zeros(n, bool); big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); keep[big] = True
        keep[1:] |= st[1:, cv2.CC_STAT_AREA] > 0.15 * st[big, cv2.CC_STAT_AREA]
        hard = keep[lab]; soft = cv2.dilate(hard.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32)
        pha = pha * soft
    if prev is not None:                                                                  # light, motion-aware temporal smoothing
        d = np.abs(pha - prev); a = np.clip(d * 4, 0.55, 1.0); pha = prev * (1 - a) + pha * a
    prev = pha
    comp = fgr * pha[..., None] + GREEN * (1 - pha[..., None])
    up = cv2.resize(np.clip(comp, 0, 1), (W, ph), interpolation=cv2.INTER_LANCZOS4)
    frame = np.empty((H, W, 3), np.float32); frame[:] = GREEN; frame[H - ph:] = up
    enc.stdin.write((np.clip(frame, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    if i % 50 == 0: print(i, flush=True)
enc.stdin.close(); enc.wait(); print("done")
