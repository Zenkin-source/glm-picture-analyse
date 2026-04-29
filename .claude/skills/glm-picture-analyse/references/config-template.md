# GLM Picture Analyse — Configuration

Place this file at `.claude/glm-picture-analyse.local.md` in your project root.

```yaml
---
api_key: "your-glm-api-key-here"
endpoint: "https://open.bigmodel.cn/api/paas/v4"
model: "glm-5v-turbo"
---
```

## Getting an API Key

1. Visit [https://open.bigmodel.cn](https://open.bigmodel.cn) and register/login
2. Navigate to the API keys section in the console
3. Create a new API key and copy it

## Endpoints

The `endpoint` field is the SDK `base_url` (NOT the full chat/completions path):

- China: `https://open.bigmodel.cn/api/paas/v4`
- International: `https://api.z.ai/api/paas/v4`
