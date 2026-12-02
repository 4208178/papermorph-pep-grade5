#!/usr/bin/env python3
"""Export a Papermorph chapter as MP4 + SRT via Playwright frame capture + ffmpeg audio mix.

Usage:
    python scripts/export_chapter.py ch01 --url http://localhost:8765/ --out dist
"""
import argparse
import asyncio
import json
import subprocess
import tempfile
from pathlib import Path

from playwright.async_api import async_playwright


async def capture_frames(chapter: str, url: str, out_dir: Path, fps: int = 30):
    """Capture frames by letting the chapter play naturally, sampling at target fps."""
    frames_dir = out_dir / f"{chapter}_frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.set_viewport_size({"width": 1600, "height": 900})

        await page.goto(f"{url}{chapter}/", wait_until="networkidle")
        await page.wait_for_timeout(1500)

        # Start the lesson
        await page.click("#coverGo")
        await page.wait_for_timeout(1000)

        # Get beat count and timings for SRT
        for _ in range(50):
            beat_count = await page.evaluate("typeof BEATS !== 'undefined' ? BEATS.length : 0")
            if beat_count > 0:
                break
            await page.wait_for_timeout(200)
        timings = await page.evaluate("window.TIMINGS || {}")

        print(f"Capturing chapter playback ({beat_count} beats, ~{sum(t.get('dur',0) for t in timings.values()):.0f}s total)...")

        # Total duration: sum of all beat durations (quiz beats included for timing)
        total_dur = sum(tdata.get("dur", 5) for tdata in timings.values())
        total_dur = min(total_dur, 300)

        frame_files = []
        frame_interval = 1.0 / fps  # seconds between frames
        elapsed = 0.0
        while elapsed < total_dur:
            frame_path = frames_dir / f"frame_{len(frame_files):06d}.png"
            await page.screenshot(path=frame_path, full_page=False)
            frame_files.append(frame_path)
            await page.wait_for_timeout(int(frame_interval * 1000))
            elapsed += frame_interval

        await browser.close()

    return frame_files, timings


def build_srt(timings: dict, srt_path: Path):
    """Generate SRT from TIMINGS word data."""
    entries = []
    idx = 1
    for beat_id, tdata in timings.items():
        dur = tdata.get("dur", 5)
        words = tdata.get("words", [])
        if not words:
            continue
        current_line = []
        current_start = words[0][0] if words else 0
        for t, w in words:
            current_line.append(w)
            if w.endswith(("。", "！", "？", ".", "!", "?", "，", ",")) or len(current_line) >= 8:
                end_t = min(t + 0.5, dur)
                entries.append((idx, current_start, end_t, " ".join(current_line)))
                idx += 1
                current_line = []
                current_start = t
        if current_line:
            entries.append((idx, current_start, dur, " ".join(current_line)))

    def srt_time(t):
        ms = round(t * 1000)
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"

    lines = []
    for n, start, end, text in entries:
        lines.append(str(n))
        lines.append(f"{srt_time(start)} --> {srt_time(end)}")
        lines.append(text)
        lines.append("")

    srt_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"SRT written: {srt_path} ({len(entries)} cues)")


def mix_audio(frame_files: list, timings: dict, out_mp4: Path, fps: int = 30, height: int = 1080, base_dir: Path = None):
    """Mix frames into MP4 with narration audio."""
    tmp_dir = Path(tempfile.mkdtemp())

    # Build ffmpeg input: frames as concat
    concat_file = tmp_dir / "frames.txt"
    with open(concat_file, "w") as f:
        for frame in frame_files:
            f.write(f"file '{frame}'\n")
            f.write(f"duration {1.0 / fps}\n")
        f.write(f"file '{frame_files[-1]}'\n")

    tmp_mp4 = tmp_dir / "video_tmp.mp4"

    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-r", str(fps),
        "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-vf", f"scale=-2:{height}",
        str(tmp_mp4),
    ]
    subprocess.run(cmd, check=True)

    # Collect audio clips in beat order (skip quiz beats)
    audio_list = tmp_dir / "audio_list.txt"
    search_base = base_dir if base_dir else Path(".")
    with open(audio_list, "w") as f:
        for beat_id, tdata in timings.items():
            mp3s = list(search_base.rglob(f"audio/zh/{beat_id}.mp3"))
            if mp3s:
                f.write(f"file '{mp3s[0].resolve()}'\n")

    tmp_mixed = tmp_dir / "audio_mixed.mp3"
    subprocess.run([
        "ffmpeg", "-v", "error", "-y",
        "-f", "concat", "-safe", "0", "-i", str(audio_list),
        "-c:a", "mp3",
        str(tmp_mixed),
    ], check=True)

    # Mux video + audio
    subprocess.run([
        "ffmpeg", "-v", "error", "-y",
        "-i", str(tmp_mp4),
        "-i", str(tmp_mixed),
        "-c:v", "copy", "-c:a", "aac", "-shortest",
        str(out_mp4),
    ], check=True)
    print(f"MP4 written: {out_mp4}")


def main():
    ap = argparse.ArgumentParser(description="Export chapter to MP4 + SRT")
    ap.add_argument("chapter", help="chNN (e.g. ch01)")
    ap.add_argument("--url", default="http://localhost:8765/")
    ap.add_argument("--out", type=Path, default=Path("dist"))
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--base-dir", type=Path, default=Path("."), help="Base dir to find audio/zh/ MP3s")
    a = ap.parse_args()

    frame_files, timings = asyncio.run(capture_frames(a.chapter, a.url, a.out, a.fps))

    out_dir = a.out
    out_dir.mkdir(parents=True, exist_ok=True)

    srt_path = out_dir / f"{a.chapter}.srt"
    build_srt(timings, srt_path)

    mp4_path = out_dir / f"{a.chapter}.mp4"
    mix_audio(frame_files, timings, mp4_path, a.fps, a.height, a.base_dir)

    print(f"Export complete: {mp4_path}, {srt_path}")


if __name__ == "__main__":
    main()
