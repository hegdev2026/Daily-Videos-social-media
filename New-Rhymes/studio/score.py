"""Rank song takes by how many lyric lines a transcriber can make out. A screen only: listen before publishing.

Usage (studio venv): python score.py specs/01.json take_a.wav take_b.wav ...
"""
import difflib, json, re, subprocess, sys
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel


def words(text):
    return re.findall(r"[a-z']+", text.lower().replace("-", " "))


def main():
    spec = json.loads(Path(sys.argv[1]).read_text())
    takes = [Path(p) for p in sys.argv[2:]]
    stems = takes[0].parent / "stems" / "htdemucs"
    new = [str(p) for p in takes if not (stems / p.stem / "vocals.wav").exists()]
    if new:
        demucs = Path(sys.executable).with_name("demucs")
        subprocess.run([demucs, "-d", "cpu", "-j", "4", "--two-stems=vocals", "-n", "htdemucs", "-o", stems.parent, *new],
                       check=True, capture_output=True)
    model = WhisperModel("medium.en", device="cpu", compute_type="int8", cpu_threads=16)
    lines = [line for _, text in spec["lyrics"] for line in text.split("\n") if line]
    ref = [w for line in lines for w in words(line)]
    for take in takes:
        pcm = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", stems / take.stem / "vocals.wav",
                                       "-ac", "1", "-ar", "16000", "-f", "f32le", "-"])
        segs, _ = model.transcribe(np.frombuffer(pcm, np.float32).copy(), condition_on_previous_text=False,
                                   word_timestamps=True)
        heard = [(w, x.start) for s in segs for x in s.words for w in words(x.word)]
        match = difflib.SequenceMatcher(None, ref, [w for w, _ in heard], autojunk=False)
        hit = set()
        for block in match.get_matching_blocks():
            hit.update(range(block.a, block.a + block.size))
        weak, i = [], 0
        for line in lines:
            n = len(words(line))
            if sum(k in hit for k in range(i, i + n)) / n < 0.75:
                weak.append(line)
            i += n
        report = {"take": take.name, "words": round(len(hit) / len(ref), 3), "weak_lines": weak,
                  "heard": [(w, round(t, 2)) for w, t in heard]}
        take.with_suffix(".score.json").write_text(json.dumps(report))
        print(f"{take.name}: {len(hit) / len(ref):.0%} of words clear, {len(weak)}/{len(lines)} weak lines", flush=True)


if __name__ == "__main__":
    main()
