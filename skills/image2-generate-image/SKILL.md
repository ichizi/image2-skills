---
name: image2-generate-image
description: Generate images through the image2 API using a bundled local script. Use when the user asks to create or generate images with image2, call the image2 API, use image2.vip image generation, produce AI-generated images through image2, or write/run image2 image generation requests.
---

# image2 Generate Image

## Overview

Use this skill to generate images through the public image2 API. Prefer the
bundled script for real API calls so requests, error handling, and output saving
stay consistent.

## Workflow

1. Collect the image prompt from the user. If the prompt is missing or unclear,
   ask for a concise image description before calling the API.
2. Check that an API key is available as `IMAGE2_API_KEY`, or ask the user to
   provide one. Do not store API keys in files.
3. Run `scripts/generate_image.py` for actual generation. Do not hand-write a
   one-off HTTP request unless the user specifically asks for code instead of
   execution.
4. Report the generated image URL or local output path. If the API returns an
   error, explain the practical fix.

## Quick Start

```bash
python scripts/generate_image.py \
  --prompt "A cute cat sitting by the window, warm sunlight on its fur" \
  --n 1 \
  --size auto \
  --quality auto \
  --response-format url \
  --output-dir ./image2-output
```

The script reads `IMAGE2_API_KEY` by default. Use `--api-key` only when the user
explicitly provides a key for that single command.

## Script Options

- `--prompt` is required and must contain at least 2 characters.
- `--api-key` overrides `IMAGE2_API_KEY` for this run only.
- `--base-url` defaults to `https://image2.vip`.
- `--model` defaults to `gpt-image-2`.
- `--n` defaults to `1` and must be between `1` and `4`.
- `--size` defaults to `auto`.
- `--quality` defaults to `auto`.
- `--response-format` defaults to `url`; supported values are `url` and
  `b64_json`.
- `--output-dir` defaults to `./image2-output`.

## API Reference

Read `references/api.md` when the user asks for API details, wants to write
integration code, or needs to understand request parameters and errors.

For current online documentation, use:

```txt
https://image2.vip/llms.txt
```

## Guardrails

- Use `POST https://image2.vip/api/v1/images/generations`.
- Always include `Authorization: Bearer <IMAGE2_API_KEY>`.
- Do not invent async polling with `/v1/tasks/{task_id}`.
- Do not use undocumented request fields such as `resolution` or `image_urls`.
- Do not treat an OpenAI API key as an image2 API key.
- Explain `insufficient_credits` as a credit balance issue.
