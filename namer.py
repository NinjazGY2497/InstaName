"""Image -> short filename. The only file that knows about Groq."""
import base64
import io
import re
from pathlib import Path

from groq import Groq
from PIL import Image

prompt = (
    "Give a short filename for this image: 2-5 words, lowercase, "
    "hyphen-separated, no extension. Describe what it actually shows "
    "(include visible app/site names or key text if relevant). "
    "Output ONLY the filename."
)


def toDataUrl(path: Path) -> str:
    """Downscale + convert to JPEG so uploads are small and fast."""
    img = Image.open(path).convert("RGB")
    img.thumbnail((1024, 1024))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def cleanName(raw: str) -> str:
    """Make model output safe to use as a Windows filename."""
    name = Path(raw.strip()).stem                     # drops ".png" if the model added one
    name = re.sub(r"[^a-z0-9]+", "-", name.lower())   # anything that isn't a letter/number -> "-"
    return name.strip("-")[:50] or "image"


def suggestName(path: Path, apiKey: str, model: str, reasoningEffort: str = "") -> str:
    client = Groq(api_key=apiKey)
    extraArgs = {"reasoning_effort": reasoningEffort} if reasoningEffort else {}
    resp = client.chat.completions.create(
        model=model,
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": toDataUrl(path)}},
            ],
        }],
        max_tokens=30,
        temperature=0.2,
        **extraArgs,
    )
    return cleanName(resp.choices[0].message.content or "")


# Standalone tester (use command: python namer.py <imagePath> [model])
if __name__ == "__main__":
    import os
    import sys

    from dotenv import load_dotenv

    if len(sys.argv) < 2:
        print("Usage: python namer.py <imagePath> [model]")
        print("Put API_KEY=your_key in a .env file next to this script.")
        sys.exit(1)

    imagePath = Path(sys.argv[1])
    model = sys.argv[2] if len(sys.argv) > 2 else "qwen/qwen3.8-27b"
    load_dotenv()  # reads API_KEY from .env
    apiKey = os.environ.get("API_KEY", "")
    reasoningEffort = "none" if "qwen" in model else ""  # thinking models need this

    if not apiKey:
        print("No API_KEY found in .env.")
        sys.exit(1)

    print(f"Model: {model}")
    print(f"Name:  {suggestName(imagePath, apiKey, model, reasoningEffort)}")