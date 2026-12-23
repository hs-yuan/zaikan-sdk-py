# zaikan-sdk-py

**[再看（zaikan.design）](https://zaikan.design)** 零依赖 Python 客户端（仅使用标准库，Python 3.9+），不需要额外 `pip install`，直接放进脚本或自动化任务即可调用 `https://api.zaikan.design/v1`。

- **密钥管理**：[zaikan.design/agent](https://zaikan.design/agent)（建议先用免费 `im_test_...` 测试密钥）
- **在线文档**：[api.zaikan.design/mcp/docs](https://api.zaikan.design/mcp/docs)
- **English README**: [README.md](./README.md)

## 使用示例

```python
import os
from zaikan import ZaikanClient

client = ZaikanClient(api_key=os.environ.get("ZAIKAN_API_KEY"))

# 1. 先询价（免鉴权、不扣点）
quote = client.estimate({
    "model_id": "video/v02",
    "resolution": "720p",
    "duration_sec": 4,
    "aspect_ratio": "16:9",
})
print("预计消耗点数:", quote["credits"])

# 2. 创建生图任务并轮询
created = client.create_task(
    model_id="image/i07",
    params={
        "prompt": "浅橡木桌上的极简陶瓷咖啡杯，柔和窗光",
        "aspectRatio": "1:1",
        "quality": "2k",
    },
)
result = client.wait_for_task(created["task"]["id"])
print(result["task"]["status"], result.get("asset"))
```

## 说明

- 按用量付费，无月费订阅，充值点数永久有效，失败自动退点。
- 结果签名下载链接 **5 分钟有效**，请及时保存文件。

## 许可

[MIT License](./LICENSE)
