# image2 Skill

An Agent Skill for generating images through the image2 API.

This repository contains only public API instructions and local helper scripts.
It does not contain image2 service source code, secrets, or private business
logic.

## Install

Install with the `skills` CLI:

```bash
npx skills add ichizi/image2-skills
```

For a non-interactive install:

```bash
npx skills add ichizi/image2-skills -y
```

For local testing after cloning this repository:

```bash
npx skills add .
```

For non-interactive local testing:

```bash
npx skills add . -y
```

## Configure

Create an image2 API key from:

```txt
https://image2.vip/zh/settings/apikeys
```

Then expose it to your agent shell:

```bash
export IMAGE2_API_KEY="your_image2_api_key"
```

The skill never stores your API key. It reads `IMAGE2_API_KEY` at runtime, or an
explicit `--api-key` passed to the bundled script.

## Use

After installing, ask your agent:

```txt
Use image2 to generate a 16:9 image of a ginger cat sitting by a sunny window.
```

The agent should use the bundled script instead of rewriting the HTTP request
from scratch.

## Skill

- `image2-generate-image` - Generate images through the image2 API.

## Notes

- The current public API endpoint is
  `POST https://image2.vip/api/v1/images/generations`.
- The API returns final image data directly as `data[].url` or
  `data[].b64_json`.
- Do not use undocumented async task APIs such as `/v1/tasks/{task_id}`.
- Do not use undocumented fields such as `resolution` or `image_urls`.
