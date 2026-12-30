"""Turn chosen shot stills into moving clips with Wan 2.2 TI2V 5B (Apache 2.0).

Usage: python animate.py specs/01.json [--fast] 3 8 11 ...   (shot numbers)
Motion prompts come from spec["motion"][shot]; writes work/<n>/clips/shot_XX.mp4
"""
import argparse, gc, json, os, time
from pathlib import Path

os.environ["USE_HUB_KERNELS"] = "NO"  # never fetch GPU code from the internet

import numpy as np
import torch
from diffusers import (AutoencoderKLWan, BitsAndBytesConfig, FlowMatchEulerDiscreteScheduler,
                       WanImageToVideoPipeline, WanTransformer3DModel)
from diffusers.utils import export_to_video
from PIL import Image
from transformers import BitsAndBytesConfig as TextBnb, UMT5EncoderModel

MODEL = "Wan-AI/Wan2.2-TI2V-5B-Diffusers"
WORK = Path.home() / "new-rhymes-studio" / "work"
SIZE, FRAMES, STEPS = (832, 480), 121, 20
NEGATIVE = ("flashing, camera shake, scene cut, morphing, deformed anatomy, extra limbs, extra head, "
            "duplicate animal, text, watermark, scary, blurry, static picture")
FAST_MODEL = "FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers"  # Apache 2.0, distilled to 3 steps


class ThreeStep(FlowMatchEulerDiscreteScheduler):
    """FastWan's sampler: at each step predict the clean video, then re-noise it to the next level."""

    def set_timesteps(self, num_inference_steps=None, device=None, **_):
        self.timesteps = torch.tensor([1000.0, 757.0, 522.0], device=device)
        self.num_inference_steps, self.i = 3, 0
        self.noise = torch.Generator("cpu").manual_seed(0)

    def step(self, flow, timestep, sample, return_dict=False, **_):
        clean = sample - self.timesteps[self.i] / 1000 * flow
        self.i += 1
        if self.i < len(self.timesteps):
            sigma = self.timesteps[self.i] / 1000
            fresh = torch.randn(sample.shape, generator=self.noise).to(sample)
            clean = (1 - sigma) * clean + sigma * fresh
        return (clean,)


def match_colour(frames, image):
    """FastWan drifts darker and harsher after frame 1; pull each frame back to the still's colours."""
    ref = np.asarray(image, np.float32).reshape(-1, 3)
    mean, std = ref.mean(0), ref.std(0)
    out = []
    for f in frames:
        x = f.astype(np.float32) * 255
        x = (x - x.reshape(-1, 3).mean(0)) / (x.reshape(-1, 3).std(0) + 1e-5) * std + mean
        out.append(np.clip(x / 255, 0, 1))
    return out


def match_levels(frames, image):
    """Give every frame the still's full tonal range (blacks to whites), channel by channel."""
    q = np.linspace(0, 100, 101)
    ref = np.percentile(np.asarray(image, np.float32).reshape(-1, 3), q, axis=0)
    first = np.percentile(frames[0].reshape(-1, 3) * 255, q, axis=0)  # one curve per clip, so no flicker
    return [np.stack([np.interp(f[..., c] * 255, first[:, c], ref[:, c]) / 255 for c in range(3)], -1).astype(np.float32)
            for f in frames]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("shots", nargs="+", type=int)
    ap.add_argument("--fast", action="store_true", help="3-step FastWan instead of 20-step Wan")
    ap.add_argument("--out", default="clips", help="folder under work/<n>")
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text())
    work = WORK / Path(a.spec).stem
    clips = work / a.out
    clips.mkdir(exist_ok=True)
    size = tuple(spec.get("size", SIZE))
    todo = [i for i in a.shots if not (clips / f"shot_{i:02d}.mp4").exists()]
    if not todo:
        return

    nf4 = dict(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.bfloat16)
    # encode all prompts on the GPU in 4-bit first (cool and quick), then free it for the video model
    torch.set_num_threads(8)
    enc = UMT5EncoderModel.from_pretrained(MODEL, subfolder="text_encoder", torch_dtype=torch.bfloat16,
                                           quantization_config=TextBnb(**nf4), device_map={"": 0})
    pipe = WanImageToVideoPipeline.from_pretrained(MODEL, text_encoder=enc, transformer=None, vae=None)
    embeds = {}
    with torch.no_grad():
        for i in todo:
            prompt = (spec["motion"][str(i)] + " " + (spec.get("scenery_style") if not spec["shots"][i][0] and "scenery_style" in spec
                      else spec.get("motion_style",
                      "Gentle natural movement, steady camera, flat even lighting that never changes, "
                      "same colours and brightness as the first frame, leaves and water moving slightly.")))
            pos, neg = pipe.encode_prompt(prompt, NEGATIVE, do_classifier_free_guidance=not a.fast, device="cuda")
            embeds[i] = (pos.cpu(), None if neg is None else neg.cpu())
    del pipe, enc
    gc.collect()
    torch.cuda.empty_cache()

    transformer = WanTransformer3DModel.from_pretrained(
        FAST_MODEL if a.fast else MODEL, subfolder="transformer", torch_dtype=torch.bfloat16,
        quantization_config=None if a.fast else BitsAndBytesConfig(**nf4))
    vae = AutoencoderKLWan.from_pretrained(MODEL, subfolder="vae",
                                    torch_dtype=torch.bfloat16 if "size" in spec else torch.float32)
    pipe = WanImageToVideoPipeline.from_pretrained(MODEL, transformer=transformer, vae=vae, text_encoder=None,
                                                   tokenizer=None, torch_dtype=torch.bfloat16)
    pipe.vae.enable_tiling()
    if a.fast:
        # full precision, streamed block by block, which leaves the card free for a 5 s clip
        pipe.scheduler = ThreeStep()
        pipe.transformer.enable_group_offload(onload_device=torch.device("cuda"), offload_type="block_level",
                                              num_blocks_per_group=1,
                                              # keep the weights on disk, not in RAM: 32 GB ran out with editors open
                                              offload_to_disk_path=str(WORK.parent / "offload"))
        pipe.vae.to("cuda")
    else:
        pipe.enable_model_cpu_offload()

    for i in todo:
        t = time.time()
        image = Image.open(work / "images" / f"shot_{i:02d}.png").convert("RGB").resize(size, Image.LANCZOS)
        pos, neg = embeds[i]
        frames = pipe(image=image, prompt_embeds=pos.cuda(), negative_prompt_embeds=None if neg is None else neg.cuda(),
                      width=size[0], height=size[1], num_frames=FRAMES, num_inference_steps=3 if a.fast else STEPS,
                      guidance_scale=1.0 if a.fast else 5.0, generator=torch.Generator("cpu").manual_seed(spec["seed"] + i + 1000 * spec.get("clip_seed", {}).get(str(i), 0))).frames[0]
        frames = (match_levels if "size" in spec else match_colour)(frames, image)
        export_to_video(frames, str(clips / f"shot_{i:02d}.mp4"), fps=24, quality=9)
        print(f"clip {i} {time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    main()
