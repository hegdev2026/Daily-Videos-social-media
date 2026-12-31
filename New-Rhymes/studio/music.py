"""Original song from the spec's lyrics with ACE-Step 1.5 (MIT).

Usage (with ACE-Step's own venv): python music.py specs/01.json [--takes 2]
Writes work/<n>/music/take_<seed>.wav
"""
import argparse, json, shutil, sys, time
from pathlib import Path

import torch

STUDIO = Path.home() / "new-rhymes-studio"
ACE = STUDIO / "ACE-Step-1.5"
sys.path.insert(0, str(ACE))

from acestep.handler import AceStepHandler
from acestep.inference import GenerationConfig, GenerationParams, generate_music
from acestep.llm_inference import LLMHandler


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--takes", type=int, default=2)
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--plan", action="store_true", help="let the 1.7B planner lay out the song; follows lyrics more closely")
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text())
    out = STUDIO / "work" / Path(a.spec).stem / "music"
    out.mkdir(parents=True, exist_ok=True)

    dit = AceStepHandler()
    msg, ok = dit.initialize_service(project_root=str(ACE), config_path="acestep-v15-turbo",
                                     device="cuda", offload_to_cpu=True, offload_dit_to_cpu=True)
    if not ok:
        sys.exit(msg)

    llm = LLMHandler()
    if a.plan:
        msg, ok = llm.initialize(checkpoint_dir=str(ACE / "checkpoints"), lm_model_path="acestep-5Hz-lm-1.7B",
                                 backend="pt", device="cuda", offload_to_cpu=True, dtype=torch.bfloat16)
        if not ok:
            sys.exit(msg)
        llm.dtype = torch.bfloat16  # it loads as float32 otherwise, which does not fit in 8 GB
        llm.llm = llm.llm.to(torch.bfloat16)

    lyrics = "\n\n".join(f"[{tag}]\n{text}".strip() for tag, text in spec["lyrics"])
    m = spec["music"]
    for take in range(a.first, a.first + a.takes):
        seed, t = spec["seed"] + take, time.time()
        params = GenerationParams(caption=m["caption"], lyrics=lyrics, vocal_language="en", bpm=m["bpm"],
                                  timesignature=m.get("timesignature", "4"), duration=m["duration"], inference_steps=8, shift=3.0,
                                  seed=seed, thinking=a.plan, use_cot_metas=False, use_cot_caption=False,
                                  use_cot_language=False, fade_out_duration=3.0)
        config = GenerationConfig(batch_size=1, use_random_seed=False, seeds=[seed], audio_format="wav")
        res = generate_music(dit, llm, params, config, save_dir=str(out / "raw"))
        if not res.success:
            sys.exit(res.error)
        shutil.copy(res.audios[0]["path"], out / f"{'plan' if a.plan else 'take'}_{seed}.wav")
        print(f"take {seed} done in {time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    main()
