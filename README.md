# zaikan-sdk-py

Zero-dependency Python client (stdlib only, Python 3.9+) for the **[zaikan.design](https://zaikan.design)** AI image & video REST API (`https://api.zaikan.design/v1`).

No `pip install` dependencies required — just drop `zaikan.py` into your script, bot, or automation pipeline.

- **API Keys**: [zaikan.design/agent](https://zaikan.design/agent) (start with a free `im_test_...` key)
- **Live Docs**: [api.zaikan.design/mcp/docs](https://api.zaikan.design/mcp/docs)
- **Chinese README**: [README.zh-CN.md](./README.zh-CN.md)

## Quick usage

```python
import os
from zaikan import ZaikanClient

client = ZaikanClient(api_key=os.environ.get("ZAIKAN_API_KEY"))

# 1. Estimate credits before spending (public & free)
quote = client.estimate({
    "model_id": "video/v02",
    "resolution": "720p",
    "duration_sec": 4,
    "aspect_ratio": "16:9",
})
print("Estimated credits:", quote["credits"])

# 2. Compare multiple video models at once
batch = client.estimate_batch([
    {"model_id": "video/v02", "resolution": "720p", "duration_sec": 15},
    {"model_id": "video/v01", "resolution": "720p", "duration_sec": 15},
])
print(batch["prices"])

# 3. Create an image task and poll until done
created = client.create_task(
    model_id="image/i07",
    params={
        "prompt": "Minimalist ceramic coffee mug on a pale oak table, soft window light",
        "aspectRatio": "1:1",
        "quality": "2k",
    },
)
result = client.wait_for_task(created["task"]["id"])
print(result["task"]["status"], result.get("asset"))
```

## Notes

- Pay as you go, no monthly subscription. Purchased credits never expire.
- USD: `$1 = 400 credits` (from `$5` one-time via Creem) · CNY: `¥1 = 100 credits`.
- Failed or timed-out tasks refund credits automatically.
- Signed download URLs expire in **5 minutes** — save outputs right away.
- Never hardcode or commit real API keys.

## License

[MIT License](./LICENSE)
