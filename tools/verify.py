"""Check a Butterfly master, or a locally rendered 1080p copy. Python 3.13."""
import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
FRAMES = {"full": 2080, "v2": 1280, "v1": 1440}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify(path, version, original, streams):
    n = FRAMES[version]
    if original:
        rows = (ROOT / "SHA256SUMS").read_text(encoding="ascii").splitlines()
        hashes = {name: digest for digest, name in (row.split() for row in rows)}
        with path.open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        require(digest == hashes[f"butterfly-{version}.mp4"], "MP4 SHA-256 mismatch")

    info = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]))
    tracks = info["streams"]
    require(len(tracks) == 2, "Expected video and audio")
    v, a = sorted(tracks, key=lambda track: track["codec_type"], reverse=True)
    require((v["codec_name"], v["width"], v["height"], v["pix_fmt"], v["color_space"])
            == ("h264", 1920, 1080, "yuv420p", "bt709"), "Video format mismatch")
    require(Fraction(v["avg_frame_rate"]) == 60 and int(v["nb_frames"]) == n,
            "Unexpected frame rate or frame count")
    require((a["codec_name"], int(a["sample_rate"]), a["channels"]) == ("aac", 48000, 2),
            "Audio format mismatch")
    for item in (v, a):
        require(abs(float(item["duration"]) - n / 60) < .001 and
                abs(float(item["start_time"])) < .001, "Track timing mismatch")

    ff = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(path),
          "-map", "0:v:0", "-map", "0:a:0"]
    subprocess.run([*ff, "-f", "null", "-"], check=True)
    if streams:
        rows = subprocess.check_output([*ff, "-c", "copy", "-f", "streamhash",
                                        "-hash", "sha256", "-"]).decode().splitlines()
        ref = json.loads((ROOT / "tools" / "streams.json").read_text())[version]
        for name, row in zip(("video", "audio"), rows, strict=True):
            require(row.split("=")[-1] == ref[name], f"Encoded {name} SHA-256 mismatch")
    print(f"OK {version}: {n} frames, {n / 60:.3f} s, full decode"
          + (", original MP4 verified" if original else "")
          + (", both streams verified" if streams else ""))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", type=Path)
    ap.add_argument("--version", choices=FRAMES, default="full")
    ap.add_argument("--original", action="store_true", help="Verify original Release bytes")
    ap.add_argument("--streams", action="store_true", help="Compare encoded H.264 and AAC separately")
    opts = ap.parse_args()
    try:
        verify(opts.file.resolve(strict=True), opts.version, opts.original, opts.streams)
    except (ValueError, OSError, subprocess.CalledProcessError, KeyError) as exc:
        sys.exit("Verification failed: " + str(exc))
