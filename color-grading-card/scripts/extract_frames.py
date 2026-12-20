#!/usr/bin/env python3
"""
Extract crisp frames from a video at specified timestamps (in seconds),
with optional normalized bounding-box cropping (x1,y1,x2,y2 in 0..1) for
inspecting software parameter panels.
"""
import argparse
import os
import cv2


def main():
    parser = argparse.ArgumentParser(description="Extract key frames from video")
    parser.add_argument("video_path", help="Path to MP4 video")
    parser.add_argument("out_dir", help="Directory to save PNG frames")
    parser.add_argument("--times", required=True, help="Comma-separated timestamps in seconds (e.g. 17.5,58,135)")
    parser.add_argument("--crop", default=None, help="Optional normalized crop box x1,y1,x2,y2 (e.g. 0.74,0.14,1.0,0.97)")
    parser.add_argument("--prefix", default="f", help="Output filename prefix")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    cap = cv2.VideoCapture(args.video_path)
    if not cap.isOpened():
        raise SystemExit(f"Failed to open video: {args.video_path}")

    crop_box = None
    if args.crop:
        crop_box = [float(v) for v in args.crop.split(",")]
        assert len(crop_box) == 4, "--crop must be x1,y1,x2,y2"

    times = [float(t.strip()) for t in args.times.split(",") if t.strip()]
    saved = []
    for t in times:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000.0)
        ret, frame = cap.read()
        if not ret:
            print(f"Warning: could not read frame at {t}s")
            continue
        if crop_box:
            h, w = frame.shape[:2]
            x1, y1, x2, y2 = int(w * crop_box[0]), int(h * crop_box[1]), int(w * crop_box[2]), int(h * crop_box[3])
            frame = frame[y1:y2, x1:x2]
        tag = str(t).rstrip("0").rstrip(".").replace(".", "_")
        out_path = os.path.join(args.out_dir, f"{args.prefix}_{tag}.png")
        cv2.imwrite(out_path, frame)
        saved.append(out_path)

    cap.release()
    print(f"Extracted {len(saved)} frames to {args.out_dir}")


if __name__ == "__main__":
    main()
