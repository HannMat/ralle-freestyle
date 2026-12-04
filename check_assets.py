"""Prueft die Web-Fassungen: stumm, 960x540, feste Keyframes, klein, richtig lang."""
import json
import subprocess
import sys
from pathlib import Path

IMG = Path(__file__).resolve().parent / "public/img"
WANT = {"hero.mp4": (14.6, 16.5), "film-02.mp4": (7.3, 8.0),
        "film-04.mp4": (7.3, 8.0), "reel.mp4": (34.0, 47.0)}
MAX_BYTES = {"hero.mp4": 2_400_000, "film-02.mp4": 3_000_000,
             "film-04.mp4": 3_600_000, "reel.mp4": 8_000_000}


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_type,width,height,nb_frames:format=duration", "-of", "json", str(path)],
        capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def keyframes(path, duration):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-skip_frame", "nokey",
         "-show_entries", "frame=pts_time", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True)
    times = [float(x.rstrip(",")) for x in out.stdout.replace("\n", " ").split() if x.strip() and x.strip() != ","]
    return times, duration / max(1, len(times))


def main():
    failures = []
    for name, (lo, hi) in WANT.items():
        path = IMG / name
        if not path.is_file():
            failures.append(f"{name}: fehlt")
            continue
        meta = probe(path)
        video = [s for s in meta["streams"] if s["codec_type"] == "video"][0]
        audio = [s for s in meta["streams"] if s["codec_type"] == "audio"]
        duration = float(meta["format"]["duration"])
        if audio:
            failures.append(f"{name}: Tonspur vorhanden")
        if (video["width"], video["height"]) != (960, 540):
            failures.append(f"{name}: {video['width']}x{video['height']} statt 960x540")
        if not lo <= duration <= hi:
            failures.append(f"{name}: {duration:.2f}s ausserhalb {lo}-{hi}s")
        if path.stat().st_size > MAX_BYTES[name]:
            failures.append(f"{name}: {path.stat().st_size / 1e6:.2f} MB zu gross")
        _, gap = keyframes(path, duration)
        if gap > 0.65:
            failures.append(f"{name}: Keyframe-Abstand {gap:.2f}s (Scrub ruckelt)")
        if not (IMG / name.replace(".mp4", ".webp")).is_file():
            failures.append(f"{name}: Poster fehlt")
        print(f"{name}: {duration:.2f}s, {path.stat().st_size // 1024} KB, keyframe {gap:.2f}s")
    for name in failures:
        print("FEHLER", name)
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
