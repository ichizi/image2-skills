# image2 API Reference

Use this reference for the current public image2 image generation API.

Online source of truth:

```txt
https://image2.vip/llms.txt
```

## Endpoint

```txt
POST https://image2.vip/api/v1/images/generations
```

## Authentication

All requests require Bearer token authentication:

```txt
Authorization: Bearer YOUR_API_KEY
```

Get an API key from:

```txt
https://image2.vip/zh/settings/apikeys
```

## Request Body

- `model`: optional string, default `gpt-image-2`.
- `prompt`: required string, at least 2 characters after trimming.
- `n`: optional integer, default `1`, allowed range `1` to `4`.
- `size`: optional string, default `auto`.
- `quality`: optional string, default `auto`.
- `response_format`: optional string, default `url`, allowed values `url` and
  `b64_json`.

## cURL Example

```bash
curl -X POST https://image2.vip/api/v1/images/generations \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-image-2",
    "prompt": "A cute cat sitting by the window, warm sunlight on its fur",
    "size": "1024x1024",
    "n": 1
  }'
```

## Python Example

```python
import requests

url = "https://image2.vip/api/v1/images/generations"
headers = {
    "Authorization": "Bearer YOUR_API_KEY",
    "Content-Type": "application/json",
}
payload = {
    "model": "gpt-image-2",
    "prompt": "A cute cat sitting by the window, warm sunlight on its fur",
    "size": "1024x1024",
    "n": 1,
}

response = requests.post(url, headers=headers, json=payload)
print(response.json())
```

## JavaScript Example

```javascript
fetch("https://image2.vip/api/v1/images/generations", {
  method: "POST",
  headers: {
    "Authorization": "Bearer YOUR_API_KEY",
    "Content-Type": "application/json"
  },
  body: JSON.stringify({
    model: "gpt-image-2",
    prompt: "A cute cat sitting by the window, warm sunlight on its fur",
    size: "1024x1024",
    n: 1
  })
})
  .then((response) => response.json())
  .then((data) => console.log(data));
```

## Successful URL Response

```json
{
  "created": 1715881600,
  "data": [
    {
      "url": "https://image2.vip/generations/img_abc123.png",
      "revised_prompt": "A cute cat sitting by the window, warm sunlight on its fur"
    }
  ]
}
```

Use `data[0].url` as the generated image URL.

## Successful Base64 Response

Send `"response_format": "b64_json"` to receive base64 image data.

```json
{
  "created": 1715881600,
  "data": [
    {
      "b64_json": "iVBORw0KGgoAAAANSUhEUgAA...",
      "revised_prompt": "A cute cat sitting by the window, warm sunlight on its fur"
    }
  ]
}
```

## Error Responses

- `400 invalid_request_error`: invalid JSON, invalid prompt, invalid `n`, or
  invalid `response_format`.
- `401 invalid_api_key`: missing, malformed, or incorrect API key.
- `429 insufficient_quota` with code `insufficient_credits`: not enough credits.
- `500 server_error` with code `generation_failed`: image generation failed.

## Agent Notes

- This API returns final image results directly.
- Do not use `GET /v1/tasks/{task_id}` or task polling.
- Do not use undocumented fields such as `resolution` or `image_urls`.
- Do not call APIMart endpoints for image2 users unless explicitly requested.
