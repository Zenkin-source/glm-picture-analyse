# GLM Picture Analyse

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

让纯文本模型获得"视觉"能力。当使用 deepseek、qwen、llama、mixtral 等无视觉能力的模型时，自动调用 GLM-5V-Turbo 多模态模型分析图片、PDF、视频等文件，分析结果无缝返回给原模型继续工作。

## 工作原理

```
纯文本模型 + 用户发送图片/PDF
       ↓
  skill 自动触发（或手动 /glm-picture-analyse）
       ↓
  Python 脚本调用 GLM-5V-Turbo API 分析文件
       ↓
  分析结果注入对话上下文
       ↓
  原模型基于分析结果继续工作
```

## 快速开始

### 1. 安装

将 `skills/glm-picture-analyse/` 复制到 `~/.claude/skills/glm-picture-analyse/`（全局可用）或项目的 `.claude/skills/glm-picture-analyse/`（仅当前项目）。

```bash
# 全局安装
cp -r skills/glm-picture-analyse ~/.claude/skills/glm-picture-analyse/
```

### 2. 配置 API Key

创建配置文件 `~/.claude/glm-picture-analyse.local.md`（全局）或 `.claude/glm-picture-analyse.local.md`（项目级）：

```yaml
---
api_key: "你的GLM-API-Key"
endpoint: "https://open.bigmodel.cn/api/paas/v4"
model: "glm-5v-turbo"
---
```

参考模板：`.claude/glm-picture-analyse.local.example.md`

#### 获取 API Key

**中国大陆用户：** 访问 [open.bigmodel.cn](https://open.bigmodel.cn) 注册并创建 API Key。

**国际用户：** 访问 [z.ai](https://z.ai) 注册并创建 API Key。

#### 端点配置

根据网络环境选择对应端点，在配置文件中修改 `endpoint` 字段：

| 适用区域 | 端点（endpoint） |
|---------|-----------------|
| 中国大陆 | `https://open.bigmodel.cn/api/paas/v4` |
| 国际 | `https://api.z.ai/api/paas/v4` |

#### 使用第三方 API 中转

支持任何兼容 OpenAI Chat Completions 格式的 GLM-5V-Turbo 代理服务，只需将 `endpoint` 改为对应地址即可：

```yaml
---
api_key: "你的第三方API-Key"
endpoint: "https://your-proxy.com/api/paas/v4"
model: "glm-5v-turbo"
---
```

> 注意：`endpoint` 填写 SDK 的 `base_url`（到 `/v4` 为止），不要包含 `/chat/completions` 路径。

### 3. 安装 Python 依赖

```bash
pip install zhipuai
```

需要 Python 3.8+，依赖 `zhipuai` SDK。

### 4. 使用

- **自动触发：** 在使用纯文本模型（如 deepseek-v4-pro）时，直接发送图片路径即可
- **手动调用：** `/glm-picture-analyse <文件路径>`

## 支持的模型

### 会触发的纯文本模型
| 系列 | 模型示例 |
|------|---------|
| DeepSeek | deepseek-v4-pro, deepseek-v4-flash, deepseek-v3, deepseek-r1 |
| Qwen | qwen-max, qwen-plus, qwen-turbo |
| Llama | llama-4-maverick, llama-4-scout, llama-3.3 |
| Mixtral | mixtral-8x22b, mixtral-8x7b |
| Flash 系列 | 各厂商 flash/fast 变体 |

### 不会触发的视觉模型
claude、gpt、gemini、qwen-vl、llama-vision 等本身具备视觉能力的模型，skill 会跳过。

## 支持的文件格式

| 类型 | 扩展名 |
|------|--------|
| 图片 | .png, .jpg, .jpeg, .gif, .webp, .bmp |
| 文档 | .pdf, .doc, .docx, .txt |
| 视频 | .mp4, .avi, .mov, .mkv, .webm |

## 配置文件位置

Skill 按以下优先级查找配置：
1. 项目级：`<project>/.claude/glm-picture-analyse.local.md`
2. 全局：`~/.claude/glm-picture-analyse.local.md`

## 故障排除

| 症状 | 原因 | 解决 |
|------|------|------|
| `zhipuai not installed` | 缺少 Python 包 | `pip install zhipuai` |
| `File not found` | 文件路径错误 | 检查路径是否正确 |
| API auth error | API Key 无效或过期 | 检查配置文件中的 api_key |
| 编码错误（Windows） | 控制台 GBK 编码 | 已内置 `sys.stdout.reconfigure(encoding='utf-8')` |

## 项目结构

```
glm-picture-analyse/
├── README.md
├── LICENSE
├── .gitignore
└── .claude/
    ├── glm-picture-analyse.local.example.md    # 配置文件模板
    └── skills/
        └── glm-picture-analyse/
            ├── SKILL.md                        # Skill 定义
            ├── scripts/
            │   └── analyze.py                  # GLM API 调用脚本
            └── references/
                └── config-template.md           # 配置详细说明
```

## 许可

MIT License
