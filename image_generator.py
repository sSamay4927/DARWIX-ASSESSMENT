"""
image_generator.py - Stable Diffusion Image Generation Pipeline

Wraps HuggingFace diffusers to generate storyboard panel images
from enhanced text prompts. Supports GPU (CUDA) and CPU inference.
"""

import os
import uuid

import torch
from PIL import Image

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
MODEL_ID = "stable-diffusion-v1-5/stable-diffusion-v1-5"
OUTPUT_DIR = os.path.join("static", "images")
IMAGE_WIDTH = 512
IMAGE_HEIGHT = 512
NUM_INFERENCE_STEPS = 30
GUIDANCE_SCALE = 7.5

DEFAULT_NEGATIVE_PROMPT = (
    "blurry, low quality, deformed, watermark, text, signature, "
    "bad anatomy, extra limbs, cropped, worst quality, jpeg artifacts, "
    "out of frame, duplicate, morbid, mutilated, poorly drawn face"
)

_pipeline = None


def _get_device() -> str:
    """Determine the best available device."""
    if torch.cuda.is_available():
        return "cuda"
    try:
        if torch.backends.mps.is_available():
            return "mps"
    except AttributeError:
        pass
    return "cpu"


def initialize_pipeline():
    """
    Lazy-load the Stable Diffusion pipeline.

    Uses float16 on CUDA for speed and VRAM savings,
    float32 on CPU. Enables attention slicing to reduce
    peak memory usage.
    """
    global _pipeline

    if _pipeline is not None:
        return _pipeline

    from diffusers import StableDiffusionPipeline

    device = _get_device()
    dtype = torch.float16 if device == "cuda" else torch.float32

    print(f"[ImageGen] Loading model '{MODEL_ID}' on {device} ({dtype})...")

    _pipeline = StableDiffusionPipeline.from_pretrained(
        MODEL_ID,
        torch_dtype=dtype,
        safety_checker=None,
        requires_safety_checker=False,
    )
    _pipeline = _pipeline.to(device)
    _pipeline.enable_attention_slicing()

    if device == "cuda":
        try:
            _pipeline.enable_xformers_memory_efficient_attention()
        except Exception:
            pass

    print(f"[ImageGen] Model loaded successfully on {device}.")
    return _pipeline


def generate_image(
    prompt: str,
    negative_prompt: str = DEFAULT_NEGATIVE_PROMPT,
    output_dir: str = OUTPUT_DIR,
    width: int = IMAGE_WIDTH,
    height: int = IMAGE_HEIGHT,
    num_steps: int = NUM_INFERENCE_STEPS,
    guidance_scale: float = GUIDANCE_SCALE,
) -> str:
    """Generate a single image from a prompt and save it to disk."""
    os.makedirs(output_dir, exist_ok=True)

    pipe = initialize_pipeline()

    with torch.no_grad():
        result = pipe(
            prompt=prompt,
            negative_prompt=negative_prompt,
            num_inference_steps=num_steps,
            guidance_scale=guidance_scale,
            width=width,
            height=height,
        )

    image: Image.Image = result.images[0]

    filename = f"{uuid.uuid4().hex}.png"
    filepath = os.path.join(output_dir, filename)
    image.save(filepath, "PNG")

    print(f"[ImageGen] Saved: {filepath}")
    return filename


def generate_storyboard_images(
    prompts: list[str],
    negative_prompt: str = DEFAULT_NEGATIVE_PROMPT,
) -> list[str]:
    """Generate images for all storyboard panels."""
    filenames = []
    total = len(prompts)

    for i, prompt in enumerate(prompts, 1):
        print(f"[ImageGen] Generating panel {i}/{total}...")
        filename = generate_image(prompt, negative_prompt=negative_prompt)
        filenames.append(filename)

    print(f"[ImageGen] Storyboard complete - {total} panels generated.")
    return filenames


# ---------------------------------------------------------------------------
# Module self-test
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    test_prompt = (
        "A modern corporate office with warm golden sunlight streaming through "
        "large windows, a confident business professional reviewing growth charts "
        "on a sleek monitor, cinematic lighting, highly detailed, photorealistic, 8K"
    )

    print("=" * 70)
    print("IMAGE GENERATION TEST")
    print("=" * 70)
    print(f"Device: {_get_device()}")
    print(f"Prompt: {test_prompt[:80]}...")
    print()

    filename = generate_image(test_prompt)
    print(f"\nGenerated: static/images/{filename}")
