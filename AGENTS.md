# PaddleOCR-VL-APP

## Overview

Single-file Gradio app (`app.py`) wrapping HuggingFace `transformers` to load
a PaddleOCR-VL model locally and provide an OCR web UI.

## Setup & Run

```bash
pip install -r requirements.txt
python app.py
```

Dependencies: `gradio`, `transformers`, `torch`, `bitsandbytes`, `accelerate`, `Pillow`, `mistral_common>=1.11.5`.

Server binds to `0.0.0.0:7860` by default.

## Model

- **Local‑only**: `local_files_only=True` — the model must already exist on disk.
- Default path: `/media/shun/bigdata/Models/PaddleOCR_VL_SFT/PaddleOCR-VL`
- Loaded via `AutoProcessor` + `AutoModelForImageTextToText` with 4‑bit
  quantization (`BitsAndBytesConfig`, `nf4`, `bfloat16`).
- The UI provides a textbox to override the path.

## Architecture Notes

- **Entrypoint**: `app.py` — defines two global variables (`processor`, `model`),
  two top‑level functions (`load_model`, `ocr`), and the Gradio `Blocks` UI.
- **OCR prompt**: hardcoded `"OCR:"` text message paired with the uploaded image.
- **Language**: UI labels and status messages are in Chinese.

## Constraints

- Requires a GPU with enough VRAM for a 4‑bit quantized VL model (~6–8 GB).
- No tests, no lint/typecheck config, no CI. Run `python app.py` to verify.
- No existing instruction files — this is the only one.
