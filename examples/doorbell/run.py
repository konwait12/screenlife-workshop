"""Build the screenlife example offline, then decode the entire result."""

from pathlib import Path
import sys
import json
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "009-edit"))


def check():
    from score import T, D, keys

    if D <= 0 or T["format"] != dict(
        width=1080, height=1920, fps=30, durationFrames=T["format"]["durationFrames"]
    ):
        raise ValueError(
            "Example requires a positive duration and 1080 x 1920 at 30 fps"
        )
    starts = [s for s, kind, _ in T["scenes"]]
    if starts[0] != 0 or starts != sorted(set(starts)) or starts[-1] >= D:
        raise ValueError("Invalid scene times")
    if any(
        k not in {"chat", "gps", "lock", "live", "black"} for _, k, _ in T["scenes"]
    ):
        raise ValueError("Unsupported scene type")
    for t, who, text in T["messages"]:
        if who != "stamp" and who not in T["people"]:
            raise ValueError(who)
        if t >= D:
            raise ValueError("Message is outside movie")
    for item in T["input"]:
        b = item["until"]
        typed = next(row[2] for row in reversed(keys) if row[1] == b)
        if [b, "R", typed] not in T["messages"]:
            raise ValueError("Sent message differs from input at " + str(b))
    print("Timeline OK", len(starts), "scenes", D, "s")


def verify(movie):
    from score import N, D

    meta = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(movie)]
        )
    )
    v, a = meta["streams"][:2]
    if (
        (v["width"], v["height"], int(v["nb_frames"]), v["avg_frame_rate"])
        != (1080, 1920, N, "30/1")
        or a["codec_type"] != "audio"
        or any(abs(float(track["duration"]) - D) > 0.05 for track in [v, a])
    ):
        raise RuntimeError("Unexpected master format or duration")
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(movie),
            "-f",
            "null",
            "-",
        ],
        check=True,
    )
    print("Decoded", N, "frames and stereo audio:", movie)


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=["check", "preview", "rehearse", "render", "verify"],
        nargs="?",
        default="rehearse",
    )
    action = parser.parse_args().action
    check()
    import phone, score, render

    try:
        track = phone.photos()
        if action == "render":
            track.require_all()
    except ValueError as exc:
        parser.error(str(exc))
    print(len(track.rows), "camera beats. Missing:", ", ".join(track.missing) or "none")
    if action == "check":
        return
    out = ROOT / "010-export"
    out.mkdir(exist_ok=True)
    movie = out / (
        "doorbell-rehearsal.mp4" if action == "rehearse" else "doorbell-final.mp4"
    )
    if action == "verify":
        return verify(movie)
    if action != "preview":
        for name in ["ffmpeg", "ffprobe"]:
            if not shutil.which(name):
                raise SystemExit("Missing tool: " + name)
    if action == "preview":
        dest = out / "preview.jpg"
        phone.boardproof(dest, [2, 6.45, 10.3, 14, 27])
        print(dest)
        return
    score.sound()
    render.render(rehearsal=action == "rehearse")
    verify(movie)


if __name__ == "__main__":
    main()
