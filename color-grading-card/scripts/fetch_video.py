#!/usr/bin/env python3
"""
Fetch verified video metadata, a lightweight A/V MP4 (for multimodal video/audio inspection),
and a 1080p HD video stream (for crisp screenshot extraction).
Supports Bilibili (direct API + yt-dlp) and any yt-dlp-supported URL.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import urllib.request


def extract_bvid(url: str):
    m = re.search(r"(BV[0-9A-Za-z]{10})", url)
    return m.group(1) if m else None


def fetch_bilibili(bvid: str, url: str, out_dir: str):
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "Referer": f"https://www.bilibili.com/video/{bvid}",
    }
    view_url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
    data = json.loads(urllib.request.urlopen(urllib.request.Request(view_url, headers=headers)).read())["data"]

    meta = {
        "platform": "bilibili",
        "id": bvid,
        "cid": data["cid"],
        "title": data["title"],
        "author": data["owner"]["name"],
        "duration": data["duration"],
        "desc": data.get("desc", ""),
        "pages": [{"page": p["page"], "part": p["part"], "duration": p["duration"]} for p in data.get("pages", [])],
    }
    with open(os.path.join(out_dir, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(json.dumps(meta, ensure_ascii=False, indent=2))

    # 1. Lightweight combined A/V MP4 via playurl (fast, no ffmpeg muxing needed)
    av_path = os.path.join(out_dir, "video_av.mp4")
    play_url = f"https://api.bilibili.com/x/player/playurl?bvid={bvid}&cid={data['cid']}&qn=80&fnval=1"
    pdata = json.loads(urllib.request.urlopen(urllib.request.Request(play_url, headers=headers)).read())
    durl = pdata.get("data", {}).get("durl", [])
    if durl:
        vreq = urllib.request.Request(durl[0]["url"], headers=headers)
        with urllib.request.urlopen(vreq) as resp, open(av_path, "wb") as f:
            while chunk := resp.read(1024 * 1024):
                f.write(chunk)
        print(f"Saved A/V MP4 -> {av_path}")

    # 2. 1080p HD video-only stream via yt-dlp for crisp frame screenshots
    hd_path = os.path.join(out_dir, "video_1080p.mp4")
    if os.path.exists(hd_path):
        os.remove(hd_path)
    cmd = [
        sys.executable, "-m", "yt_dlp",
        "-f", "30080/30077/100026/30064/bestvideo[height<=1080][ext=mp4]/bestvideo[ext=mp4]",
        "-o", hd_path,
        url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0 and os.path.exists(hd_path):
        print(f"Saved 1080p HD MP4 -> {hd_path}")
    else:
        print("1080p download skipped/failed, falling back to video_av.mp4:", res.stderr[-300:])


def fetch_generic(url: str, out_dir: str):
    # Dump metadata
    meta_res = subprocess.run(
        [sys.executable, "-m", "yt_dlp", "--dump-single-json", "--no-playlist", url],
        capture_output=True, text=True, check=True
    )
    info = json.loads(meta_res.stdout)
    meta = {
        "platform": info.get("extractor_key", "generic"),
        "id": info.get("id", ""),
        "title": info.get("title", ""),
        "author": info.get("uploader", ""),
        "duration": info.get("duration", 0),
        "desc": info.get("description", ""),
    }
    with open(os.path.join(out_dir, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(json.dumps(meta, ensure_ascii=False, indent=2))

    av_path = os.path.join(out_dir, "video_av.mp4")
    subprocess.run([
        sys.executable, "-m", "yt_dlp",
        "-f", "best[height<=480][ext=mp4]/best[ext=mp4]/best",
        "-o", av_path, "--no-playlist", url
    ], check=True)
    print(f"Saved A/V MP4 -> {av_path}")

    hd_path = os.path.join(out_dir, "video_1080p.mp4")
    subprocess.run([
        sys.executable, "-m", "yt_dlp",
        "-f", "bestvideo[height<=1080][ext=mp4]/best[height<=1080][ext=mp4]",
        "-o", hd_path, "--no-playlist", url
    ], check=False)
    if os.path.exists(hd_path):
        print(f"Saved 1080p HD MP4 -> {hd_path}")


def main():
    parser = argparse.ArgumentParser(description="Fetch video for study card creation")
    parser.add_argument("url", help="Video URL")
    parser.add_argument("out_dir", help="Directory to save assets")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    bvid = extract_bvid(args.url)
    if bvid:
        fetch_bilibili(bvid, args.url, args.out_dir)
    else:
        fetch_generic(args.url, args.out_dir)


if __name__ == "__main__":
    main()
