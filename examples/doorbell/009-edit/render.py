"""Master 1080 x 1920, true 30 fps UI, hold each door camera still for its authored duration."""

from phone import *
import time, subprocess


def sample(i):
    t = i / FPS
    a, k, _ = T["scenes"][shot(t)]
    if t - a < 0.37 or any(x <= t < y for x, y, *_ in T["banner"]):
        return i
    if k == "chat":
        if any(x <= t <= y + 0.24 for x, y in T["keyboard"]):
            return i
        ts = max(x for x, *_ in T["messages"] if x <= t)
        if t - ts > 0.20:
            return k, clock(t), ts
    if k == "black":
        return k

    if k == "live":
        return k, photos().index(round((t - a) * FPS)), clock(t, True)
    return i


def render(*, rehearsal=False):
    if not rehearsal:
        photos().require_all()
    out = (
        P
        / "010-export"
        / ("doorbell-rehearsal.mp4" if rehearsal else "doorbell-final.mp4")
    )
    out.parent.mkdir(exist_ok=True)
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1080x1920",
        "-r",
        str(FPS),
        "-i",
        "pipe:0",
        "-i",
        str(P / "008-audio" / "mix.wav"),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-vf",
        "scale=out_color_matrix=bt709,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "17",
        "-threads",
        "6",
        "-af",
        "volume=5dB,alimiter=limit=0.82:attack=4:release=90:level=false:latency=true",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        "-metadata",
        "title=" + T["title"] + "",
        str(out),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    start = time.monotonic()
    prev = None
    try:
        for i in range(N):
            tag = sample(i)
            if tag != prev:
                picture = frame(i / FPS)
                if rehearsal:
                    pen = Draw(picture)
                    pen.rect(128, 602, 104, 22, "#20262d", 5)
                    pen.txt(180, 613, "排练预览", 12, "#ffcb83")
                raw = picture.tobytes()
                prev = tag
            proc.stdin.write(raw)
            if i % 450 == 0:
                print(
                    "timecode",
                    i / FPS,
                    "elapsed",
                    round(time.monotonic() - start, 1),
                    flush=True,
                )
    finally:
        proc.stdin.close()
        status_code = proc.wait()
    if status_code:
        raise RuntimeError("ffmpeg failed")
    print("done", N, round(time.monotonic() - start, 1), out)


if __name__ == "__main__":
    render()
