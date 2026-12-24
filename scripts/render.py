#!/usr/bin/env python3
"""Download and assemble Veo clips with FFmpeg. Python standard library only."""
import argparse
import json
import pathlib
import re
import shutil
import subprocess
import time
import urllib.parse
import urllib.request

WORK = pathlib.Path("work")
OUT = pathlib.Path("output")

def run(command):
    subprocess.run(command, check=True)

def probe(path):
    return json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format",
        "-of", "json", str(path)
    ]))

def duration(path):
    return float(probe(path)["format"]["duration"])

def get_asset(source, destination):
    source = str(source)
    if source.startswith("https://"):
        for attempt in range(3):
            try:
                request = urllib.request.Request(source, headers={"User-Agent": "mhkclips-renderer/1.0"})
                with urllib.request.urlopen(request, timeout=120) as response, destination.open("wb") as output:
                    shutil.copyfileobj(response, output)
                if destination.stat().st_size < 1000:
                    raise ValueError("Asset is unexpectedly small")
                return
            except Exception:
                destination.unlink(missing_ok=True)
                if attempt == 2:
                    raise
                time.sleep(2 ** attempt)
    else:
        path = pathlib.Path(source)
        if not path.is_file():
            raise FileNotFoundError(f"Missing local asset: {path}")
        shutil.copyfile(path, destination)

def has_stream(path, kind):
    return any(s.get("codec_type") == kind for s in probe(path)["streams"])

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", default="manifest.json")
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    WORK.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    data = json.loads(pathlib.Path(args.manifest).read_text())
    all_shots = data["shots"]
    if not args.preview and len(all_shots) != 60:
        raise ValueError("Full film must have exactly 60 shots")
    shots = all_shots[:3] if args.preview else all_shots
    if not shots:
        raise ValueError("No shots in manifest")
    clips = []
    for index, shot in enumerate(shots, 1):
        source = WORK / f"source_{index:03d}.mp4"
        get_asset(shot["url"], source)
        if not has_stream(source, "video"):
            raise ValueError(f"Shot {index} lacks video")
        target = float(shot.get("duration", 8))
        if target <= 0 or duration(source) + 0.15 < target:
            raise ValueError(f"Shot {index} shorter than requested {target}s")
        clip = WORK / f"clip_{index:03d}.mp4"
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
             "-i", str(source), "-t", str(target),
             "-vf", "scale=1920:1080:force_original_aspect_ratio=decrease,"
                    "pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30,format=yuv420p",
             "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", str(clip)])
        clips.append(clip)
    listing = WORK / "concat.txt"
    listing.write_text("".join(f"file '{clip.resolve()}'\n" for clip in clips))
    video = WORK / "video.mp4"
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat",
         "-safe", "0", "-i", str(listing), "-c", "copy", str(video)])
    narration = WORK / "narration.wav"
    get_asset(data["narration"], narration)
    if not has_stream(narration, "audio"):
        raise ValueError("Narration has no audio stream")
    vd, nd = duration(video), duration(narration)
    if not args.preview and (abs(vd - 480) > 5 or abs(nd - vd) > 8):
        raise ValueError(f"Full film duration mismatch: video={vd:.1f}s narration={nd:.1f}s")
    volume = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(narration),
                             "-af", "volumedetect", "-vn", "-f", "null", "-"],
                            capture_output=True, text=True)
    match = re.search(r"max_volume:\s*([-\d.]+) dB", volume.stderr)
    if not match or float(match.group(1)) < -45:
        raise ValueError("Narration is silent or extremely quiet")
    inputs = ["-i", str(video), "-i", str(narration)]
    filters = "[1:a]volume=1.0[aout]"
    if data.get("music"):
        music = WORK / "music.mp3"
        get_asset(data["music"], music)
        if not has_stream(music, "audio"):
            raise ValueError("Music lacks audio")
        inputs += ["-stream_loop", "-1", "-i", str(music)]
        filters = ("[1:a]volume=1.0[n];[2:a]volume=0.10[m];"
                   "[n][m]amix=inputs=2:duration=first:dropout_transition=2[aout]")
    final = OUT / ("preview.mp4" if args.preview else "mhkclips_8min.mp4")
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *inputs,
         "-filter_complex", filters, "-map", "0:v:0", "-map", "[aout]",
         "-t", str(vd), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart", str(final)])
    if final.stat().st_size < 10000:
        raise ValueError("Rendered output too small")
    report = {"preview": args.preview, "shots": len(shots),
              "video_seconds": duration(final), "narration_seconds": nd,
              "output": str(final)}
    (OUT / "qc.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
