#!/usr/bin/env python3
"""
Render a 1080px HTML study card into a crisp 2x full-page PNG using headless
Google Chrome via CDP, and optionally slice into 3 vertical JPG previews for
visual QC.
"""
import argparse
import base64
import json
import os
import socket
import subprocess
import time
import urllib.request
import cv2
import websocket


CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome",
    "chromium",
]


def find_chrome() -> str:
    for path in CHROME_CANDIDATES:
        if os.path.exists(path):
            return path
    raise SystemExit("Google Chrome not found. Please install Google Chrome.")


def pick_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main():
    parser = argparse.ArgumentParser(description="Render HTML study card to 2x PNG")
    parser.add_argument("html_path", help="Absolute path to study_card.html")
    parser.add_argument("out_png", help="Absolute path to output PNG")
    parser.add_argument("--width", type=int, default=1080, help="CSS viewport width (default: 1080)")
    parser.add_argument("--scale", type=float, default=2.0, help="Device scale factor (default: 2.0)")
    parser.add_argument("--qc-dir", default=None, help="Optional directory to write 3 vertical QC slice JPGs")
    args = parser.parse_args()

    html_abs = os.path.abspath(args.html_path)
    out_abs = os.path.abspath(args.out_png)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)

    chrome = find_chrome()
    port = pick_free_port()
    url = f"file://{html_abs}"

    proc = subprocess.Popen(
        [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            f"--remote-debugging-port={port}",
            f"--window-size={args.width},1600",
            "--hide-scrollbars",
            url,
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    try:
        tabs = None
        for _ in range(50):
            try:
                tabs = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/json").read())
                if tabs and tabs[0].get("webSocketDebuggerUrl"):
                    break
            except Exception:
                time.sleep(0.15)
        if not tabs:
            raise SystemExit("Timed out connecting to headless Chrome CDP")

        ws = websocket.create_connection(tabs[0]["webSocketDebuggerUrl"])

        def cdp(method, params=None, mid=1):
            ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
            while True:
                msg = json.loads(ws.recv())
                if msg.get("id") == mid:
                    return msg["result"]

        time.sleep(0.8)
        metrics = cdp("Page.getLayoutMetrics", mid=1)
        height = int(metrics["cssContentSize"]["height"])
        cdp(
            "Emulation.setDeviceMetricsOverride",
            {"width": args.width, "height": height, "deviceScaleFactor": args.scale, "mobile": False},
            mid=2,
        )
        time.sleep(0.35)
        shot = cdp("Page.captureScreenshot", {"format": "png", "fromSurface": True}, mid=3)
        with open(out_abs, "wb") as f:
            f.write(base64.b64decode(shot["data"]))
        ws.close()
        print(f"Rendered {int(args.width * args.scale)}x{int(height * args.scale)} PNG -> {out_abs}")
    finally:
        proc.terminate()
        proc.wait(timeout=5)

    if args.qc_dir:
        os.makedirs(args.qc_dir, exist_ok=True)
        img = cv2.imread(out_abs)
        h, w = img.shape[:2]
        step = h // 3
        for i in range(3):
            y1 = i * step
            y2 = h if i == 2 else (i + 1) * step
            p = os.path.join(args.qc_dir, f"part_{i + 1}.jpg")
            cv2.imwrite(p, img[y1:y2, :], [cv2.IMWRITE_JPEG_QUALITY, 92])
        print(f"Wrote 3 QC slices to {args.qc_dir}")


if __name__ == "__main__":
    main()
