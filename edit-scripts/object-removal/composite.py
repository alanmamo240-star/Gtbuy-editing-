"""Remove clothes rack + desk: per frame, the removal region is replaced by the clean plate (re-lit to the frame), and the
person (RVM alpha, gated by a person mask) is composited back on top. Output 1080 wide, original 3:4 framing."""
import subprocess, sys, numpy as np, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
SRC, OUT = sys.argv[1], sys.argv[2]
F = np.load("frames.npy"); A = np.load("alpha.npy").astype(np.float32) / 255; FG = np.load("fgr.npy")
plate = cv2.cvtColor(cv2.imread("clean_plate2.png"), cv2.COLOR_BGR2RGB).astype(np.float32)
orig_plate = cv2.cvtColor(cv2.imread("plate.png"), cv2.COLOR_BGR2RGB).astype(np.float32)
M = np.load("rm_final2.npy").astype(np.float32); H, W = M.shape
Ms = cv2.GaussianBlur(cv2.dilate(M, np.ones((5, 5), np.uint8)), (0, 0), 3)[..., None]
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=sys.argv[3]),
      running_mode=vision.RunningMode.VIDEO, output_confidence_masks=True))
ref_bg = (orig_plate.mean(2) > 0) & (M < 0.5)                    # pixels used to measure per-frame exposure drift
OW, OH = 1080, 1440
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", "299/12", "-i", "-",
                        "-i", SRC, "-map", "0:v", "-map", "1:a:0", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
prev = None
for i in range(len(F)):
    fr = F[i].astype(np.float32)
    r = seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(F[i])), int(i * 1000 / 24.9))
    pm = (1 - cv2.resize(r.confidence_masks[0].numpy_view(), (W, H))) > 0.5
    pm = cv2.GaussianBlur(cv2.dilate(pm.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))).astype(np.float32), (0, 0), 4)
    a = np.clip((A[i] - 0.04) / 0.92, 0, 1) * np.clip(pm * 1.2, 0, 1)
    if prev is not None: d = np.abs(a - prev); k = np.clip(d * 4, 0.55, 1); a = prev * (1 - k) + a * k
    prev = a
    bgmask = ref_bg & (a < 0.02)                                 # exposure/white balance match of the plate to this frame
    gain = (fr[bgmask].mean(0) + 1) / (orig_plate[bgmask].mean(0) + 1)
    pl = np.clip(plate * gain, 0, 255)
    bg = fr * (1 - Ms) + pl * Ms                                  # room with rack + desk removed
    fg = FG[i].astype(np.float32)
    comp = bg * (1 - a[..., None]) + np.where(Ms > 0.01, fg, fr) * a[..., None]
    out = cv2.resize(np.clip(comp, 0, 255).astype(np.uint8), (OW, OH), interpolation=cv2.INTER_LANCZOS4)
    enc.stdin.write(out.tobytes())
    if i % 60 == 0: print(i, flush=True)
enc.stdin.close(); enc.wait(); print("done")
