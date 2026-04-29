---
name: glm-picture-analyse
description: Use when the current model is a pure text model (deepseek, qwen, llama, mixtral, flash variants without vision capabilities) and the user provides images, screenshots, PDFs, videos, or other multimodal files that the model cannot process directly. Also use when the user explicitly invokes /glm-picture-analyse or asks to analyze an image with GLM.
---

# GLM Picture Analyse

Delegate multimodal file analysis to GLM-5V-Turbo when the current model lacks vision capabilities.

## The Rule

When a pure text model encounters an image, screenshot, PDF, video, or other non-text file, call GLM-5V-Turbo to analyze it, then feed the result back into the conversation so the original model can continue working with the visual information.

## When to Trigger

1. **Auto-detect:** The current model is pure text AND the user's message references an image path, screenshot, PDF, or multimodal file
2. **Manual:** The user types `/glm-picture-analyse <file_path>` or asks to "analyze this image with GLM"

## Pure Text Model Detection

Read the `ANTHROPIC_MODEL` environment variable. The model is considered pure text (needs GLM) if its name contains one of these keywords:

- `deepseek` (deepseek-v4-pro, deepseek-v4-flash, deepseek-v3, deepseek-r1)
- `qwen` (qwen-max, qwen-plus, qwen-turbo — NOT qwen-vl series)
- `llama` (llama-4-maverick, llama-4-scout, llama-3.3 — NOT llama-vision)
- `mixtral` (mixtral-8x22b, mixtral-8x7b)
- `flash` (most flash/fast variants lack vision)

Exclusion: if the model name also contains `vision`, `vl`, `multimodal`, `claude`, `gpt`, or `gemini`, it likely has vision capabilities — skip GLM.

If `ANTHROPIC_MODEL` is not set or doesn't match any keyword, check if the user's input contains file paths to images/PDFs. If so, proceed anyway.

## Workflow

### Step 1: Read Configuration

Read the config file. Check in order:
1. Project-level: `.claude/glm-picture-analyse.local.md` in the project root
2. Global: `~/.claude/glm-picture-analyse.local.md`

Use the first one found. Parse the YAML frontmatter:

```
---
api_key: "<key>"
endpoint: "<url>"
model: "glm-5v-turbo"
---
```

If neither file exists, tell the user: "GLM Picture Analyse needs configuration. Create `~/.claude/glm-picture-analyse.local.md` with your GLM API key. See `references/config-template.md` for a template."

If `api_key` is missing or still the placeholder value, ask the user to provide their GLM API key.

### Step 2: Determine the Prompt

Use the user's current question as the prompt. If the user just provided a file without a specific question, use a default: "Please describe this image in detail, including all visible elements, text, layout, and any notable details."

### Step 3: Call the Analysis Script

```bash
python "<skill_dir>/scripts/analyze.py" \
  --file "<path-to-file>" \
  --prompt "<user-question>" \
  --api-key "<api-key-from-config>" \
  --endpoint "<endpoint-from-config>" \
  --model "<model-from-config>"
```

For multiple files, pass `--file` multiple times.

The script outputs a single JSON line to stdout. Parse it:

- Success: `{"success": true, "content": "analysis text..."}`
- Failure: `{"success": false, "error": "error message..."}`

If the script fails with a `zhipuai` import error, install it:
```bash
pip install zhipuai
```
Then retry.

### Step 4: Inject Results

On success, present the analysis content as if the model itself can now "see" the file. Do not add meta-commentary like "GLM analyzed this" — just provide the analysis so the original model can reason about the content naturally.

On failure, report the error to the user and suggest troubleshooting steps.

### Step 5: Continue

The original model now has the visual information it needs. Continue the conversation using the analysis results as context.

## Supported File Types

| Type | Extensions |
|------|-----------|
| Images | .png, .jpg, .jpeg, .gif, .webp, .bmp |
| Documents | .pdf, .doc, .docx, .txt |
| Video | .mp4, .avi, .mov, .mkv, .webm |

## Common Failures

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| `zhipuai not installed` | Missing Python package | `pip install zhipuai` |
| `File not found` | Wrong path | Verify the file path |
| `Unsupported file type` | File format not in supported list | Convert to a supported format |
| API auth error | Invalid or expired API key | Check API key in config file |

## Red Flags

- "I'll just describe what I think is in the image" — the model CANNOT see it, use GLM
- "Let me try to read this PDF directly" — pure text models cannot parse PDFs, use GLM
- Skipping the config check — always read config first, the API key is needed
