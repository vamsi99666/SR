"""Snap speech-to-text word boundaries to the actual sound.

Speech-to-text sometimes folds a pause into the next word (a 1.1 s silence
counted as part of a word) or runs the last word into trailing silence. Then
tighten.py cannot see the pause and the dead air stays in. This moves each
word's start past any leading silence and its end before any trailing silence.

  python snap_words.py <raw_dir> <words_in.json> <words_out.json>
"""
import json
import subprocess
import sys

import numpy as np

SR, HOP = 16000, 160          # 10 ms frames
SILENT_DB = -45               # below the line's peak


def frames_db(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    n = len(x) // HOP
    e = np.sqrt((x[:n * HOP].reshape(n, HOP) ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(e)
    return db - db.max()


def main():
    raw_dir, src, dst = sys.argv[1:4]
    words = json.load(open(src, encoding="utf-8"))
    out = {}
    for k, ws in words.items():
        db = frames_db(f"{raw_dir}/{int(k):02d}.mp3")
        loud = db > SILENT_DB
        fixed = []
        for w, s, e in ws:
            a, b = int(s * 100), min(int(e * 100), len(loud) - 1)
            while a < b and not loud[a]:
                a += 1
            while b > a and not loud[b]:
                b -= 1
            ns, ne = a / 100, (b + 1) / 100
            if (ns - s) > 0.15 or (e - ne) > 0.15:
                print(f"line {k}: {w} {s:.2f}-{e:.2f} -> {ns:.2f}-{ne:.2f}")
            fixed.append([w, round(ns, 3), round(max(ne, ns + 0.05), 3)])
        out[k] = fixed
    json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    main()
