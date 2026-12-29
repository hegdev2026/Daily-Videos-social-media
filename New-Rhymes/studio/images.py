"""Character references, shot stills and thumbnail art with FLUX.2 klein 4B (Apache 2.0).

Usage: python images.py specs/01.json [--only refs|shots] [--limit N]
Existing files are kept, so delete a PNG to regenerate it.
"""
import argparse, gc, json, os, time
from pathlib import Path

os.environ["USE_HUB_KERNELS"] = "NO"  # never fetch GPU code from the internet

import torch
from diffusers import BitsAndBytesConfig, Flux2KleinPipeline, Flux2Transformer2DModel
from PIL import Image
from transformers import AutoModel, BitsAndBytesConfig as TextBnb

MODEL = "black-forest-labs/FLUX.2-klein-4B"
WIDE = (1344, 768)
ROOT = Path(__file__).resolve().parent.parent
WORK = Path.home() / "new-rhymes-studio" / "work"


def jobs(spec):
    """(name, prompt, reference character names, (w, h), seed)"""
    out, seed = [], spec["seed"]
    for i, (name, desc) in enumerate(spec["characters"].items()):
        prompt = (f"Full body character portrait of {desc}. Three-quarter view, the whole animal visible, "
                  f"{spec.get('ref_background', 'plain soft neutral background')}. {spec['style'].split(',')[0]}, soft even light, sharp detail.")
        out.append((f"ref_{name}", prompt, [], (1024, 1024), seed + i))
    scenes = [(f"shot_{i:02d}", c, d) for i, (c, d) in enumerate(spec["shots"])]
    scenes.append(("thumb", *spec["thumbnail"]))
    for i, (name, chars, desc) in enumerate(scenes):
        refs = [c for c in chars.split(",") if c]
        same = " Keep each animal exactly as in the reference images: same colours, markings and proportions." if refs else ""
        who = "" if not refs else " Animals present, exactly one of each: " + "; ".join(spec["characters"][c] for c in refs) + "."
        style = spec["style"]
        if desc.startswith(("close-up", "medium")):
            style = spec["closeup_style"]
            desc = "Tight close-up shot filling the whole frame, shallow depth of field: " + desc
        seed_i = seed + 100 + i + 1000 * spec.get("reseed", {}).get(name, 0)
        out.append((name, f"{desc}.{who}{same} {style}.", refs, WIDE, seed_i))
    return out


def encode(todo):
    """Run the text encoder alone, then free it so the transformer fits in 8 GB."""
    enc = AutoModel.from_pretrained(MODEL, subfolder="text_encoder", torch_dtype=torch.bfloat16,
                                    quantization_config=TextBnb(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                                                bnb_4bit_compute_dtype=torch.bfloat16),
                                    device_map={"": 0})
    pipe = Flux2KleinPipeline.from_pretrained(MODEL, text_encoder=enc, transformer=None, vae=None)
    embeds = {}
    with torch.no_grad():
        for name, prompt, *_ in todo:
            embeds[name] = pipe.encode_prompt(prompt=prompt, device="cuda")[0].cpu()
    del pipe, enc
    gc.collect()
    torch.cuda.empty_cache()
    return embeds


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--only", choices=["refs", "shots"])
    ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text())
    out = WORK / Path(a.spec).stem / "images"
    out.mkdir(parents=True, exist_ok=True)

    todo = [j for j in jobs(spec) if not (out / f"{j[0]}.png").exists()]
    if a.only:
        todo = [j for j in todo if j[0].startswith("ref_") == (a.only == "refs")]
    todo = todo[: a.limit]
    if not todo:
        return
    embeds = encode(todo)

    transformer = Flux2Transformer2DModel.from_pretrained(
        MODEL, subfolder="transformer", torch_dtype=torch.bfloat16,
        quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                               bnb_4bit_compute_dtype=torch.bfloat16))
    pipe = Flux2KleinPipeline.from_pretrained(MODEL, transformer=transformer, text_encoder=None,
                                              tokenizer=None, torch_dtype=torch.bfloat16)
    pipe.enable_model_cpu_offload()

    for name, _, refs, (w, h), seed in todo:
        t = time.time()
        kwargs = {}
        if refs:
            kwargs["image"] = [Image.open(out / f"ref_{r}.png").convert("RGB").resize((768, 768)) for r in refs]
        img = pipe(prompt_embeds=embeds[name].to("cuda"), width=w, height=h, num_inference_steps=4,
                   guidance_scale=1.0, generator=torch.Generator("cpu").manual_seed(seed), **kwargs).images[0]
        img.save(out / f"{name}.png")
        print(f"{name} {time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    main()
