# Multi-Agent Image (OpenClaw 适配版)

## 来源说明

本 skill 适配自 [kangarooking/kangarooking-skills](https://github.com/kangarooking/kangarooking-skills/tree/main/multi-agent-image) 的 `multi-agent-image` 项目，在其基础上进行了 OpenClaw 适配与优化。

原始项目面向 Hermes 运行环境，本版本针对 OpenClaw 进行了路径重构、API Key 配置内化、文档优化等工作。

---
## 应用案例

问：请你帮我使用multi-agent-image这个skills设计一张就是宣传“multi-agent-image”这个skills的海报

答：（基于openclaw的设计师Agent）

![输入图片说明](demo.png)

---

## 本版本主要修改与适配

| 修改项 | 原始版本 | 适配版本 |
|--------|---------|---------|
| 运行时路径 | `~/.hermes/agents/multi-agent-image/` | Skill 目录相对路径（`./scripts/`、`./output/`、`./case_library/`） |
| API Key 配置 | 仅环境变量 `OPENAI_API_KEY` | 新增 `config/api_key.txt` 配置 + 环境变量双重支持 |
| install.py | 部署脚本（复制到 Hermes 目录） | 配置检查脚本（检查依赖、API Key、创建目录） |
| Agent 文档 | 面向 Stable Diffusion / DALL-E 3 | 重写为 GPT-Image-2 参数体系 |
| quick_start.py | 默认模式 | 标注为"非默认"，仅用户明确要求时使用 |
| SKILL.md | Hermes 风格 | 重写为 OpenClaw Skill 格式，含 metadata |
| 路径引用 | `Path.home() / ".hermes/..."` | `Path(__file__).parent.absolute()` 相对定位 |

---

## 核心能力

### 多阶段生成工作流

```
用户需求 → Prompt 分析 → 风格决策 → 设计编译 → GPT-Image-2 生成 → 质量审核 → 归档
```

- **Prompt 工程师**：分析用户需求，提取核心主题、风格、场景
- **风格研究员**：确定 task 类型、direction、aspect、quality 参数
- **设计编译器**：将 brief 编译为结构化高质量 prompt
- **GPT-Image-2**：通过 apimart.ai 生成图片
- **质量审核 + 归档**：评分并保存到案例库

### 案例库

自动保存历史生成结果，支持：
- 按 task 类型分类
- 关键词搜索
- 风格参考复用（图生图）

### 批量与系列生成

- **批量生成**：同需求多风格 / 同需求多比例 / 多需求批量
- **系列套图**：母图确定视觉语言，子图保持风格一致

---

## 快速开始（首次配置）

### 第一步：配置 API Key

1. 访问 [apimart.ai](https://apimart.ai) 注册账号并获取 GPT-Image-2 API Key
2. 复制配置文件：

```bash
cd /path/to/multi-agent-image
cp config/api_key.txt.template config/api_key.txt
```

3. 编辑 `config/api_key.txt`，将 `YOUR_API_KEY_HERE` 替换为您的实际 API Key（只保留一行，无多余空格）

### 第二步：验证配置

```bash
python3 scripts/install.py
```

输出应显示：
```
✅ requests 已安装
✅ API Key 已配置 (config/api_key.txt)
✅ 目录结构:
```

### 第三步：生成图片

**方式 A：完整工作流（默认，推荐）**

```python
import sys
sys.path.insert(0, "scripts")
from orchestrator_v2 import run

run("AI训练营招生海报，专业活力，面向转行年轻人")
```

**方式 B：交互式生成（适合需要用户确认的场景）**

```python
from scripts.interactive_run import prepare, execute

# 展示案例选择
text = prepare("帮我做张 AI 训练营海报", task="poster")
print(text)
# 用户回复选择后执行
result = execute("帮我做张 AI 训练营海报", user_choice="1", task="poster")
```

**方式 C：快速生成 ⚠️ 非默认，仅用户明确要求时使用**

```python
from scripts.quick_start import generate

generate("赛博朋克猫咪海报")
```

---

## 目录结构

```
multi-agent-image/
├── SKILL.md                          # OpenClaw Skill 主文档（AI Agent 读取）
├── README.md                         # 本文档
├── config/
│   └── api_key.txt.template         # API Key 配置模板
├── scripts/
│   ├── design_compiler.py           # 内置设计编译器（核心）
│   ├── design_image.py              # 设计编译器 CLI 工具
│   ├── gpt_image2_generator.py      # GPT-Image-2 API 调用
│   ├── orchestrator_v2.py            # 完整工作流入口
│   ├── interactive_run.py           # 交互式两阶段生成
│   ├── batch_generator_v2.py        # 批量生成
│   ├── series_generator.py           # 系列套图生成
│   ├── case_library.py               # 案例库系统
│   ├── case_selector.py              # 案例选择器
│   ├── quick_start.py                # ⚠️ 非默认快速模式
│   └── install.py                    # 配置检查脚本
├── references/
│   └── agents/                      # Agent 角色定义文档
│       ├── prompt_engineer.md
│       ├── style_scout.md
│       ├── image_generator.md
│       ├── qa_bot.md
│       └── metadata_manager.md
├── output/                          # 生成图片输出目录
├── case_library/                    # 案例库目录
│   ├── poster/
│   ├── product/
│   ├── ppt/
│   ├── infographic/
│   └── teaching/
└── templates/
    └── linear_batch.py
```

---

## 核心参数说明

### task 类型

| task | 场景 | 默认 aspect |
|------|------|-------------|
| poster | 海报、封面、主视觉 | 3:4 |
| product | 商品图、电商主图 | 1:1 |
| ppt | 演示配图、章节页 | 16:9 |
| infographic | 信息图、流程图 | 4:3 |
| teaching | 教学演示、培训材料 | 16:9 |

### direction 风格方向

| direction | 特点 |
|-----------|------|
| conservative | 简洁、专业、克制 |
| balanced | 有活力但专业（**默认**） |
| bold | 高对比、冲击力、戏剧化 |

### aspect 比例

`1:1` / `3:4` / `4:3` / `16:9` / `9:16` / `3:2` / `2:3` / `4:5` / `5:4` / `2:1` / `1:2` / `21:9` / `9:21`

### quality 质量级别

| quality | 特点 | 适用场景 |
|---------|------|---------|
| draft | 快速预览 | 确认构图方向 |
| final | 标准交付（**默认**） | 大多数商业场景 |
| premium | 高精度 | 正式交付、打印物料 |

---

## 完整工作流示例

```python
import sys
sys.path.insert(0, "scripts")
from orchestrator_v2 import run

# 完整工作流（包含 Prompt 分析 → 风格决策 → 设计编译 → 生成 → 归档）
result = run(
    "AI训练营招生海报，专业活力，面向转行年轻人，强调实战和就业",
    use_reference=True,     # 是否参考案例库（默认 True）
    task="poster",          # 可选：强制指定 task 类型
    direction="balanced",  # 可选：强制指定风格方向
    aspect="3:4",          # 可选：强制指定比例
    quality="final"        # 可选：强制指定质量
)

if result["success"]:
    print(f"生成成功: {result['filepath']}")
    print(f"链接（24h有效）: {result['url']}")
else:
    print(f"生成失败: {result['error']}")
```

## 批量生成示例

```python
from scripts.batch_generator_v2 import batch_styles, batch_aspects, batch_briefs

# 同需求多风格（conservative / balanced / bold）
batch_styles("AI训练营海报", task="poster")

# 同需求多比例
batch_aspects("AI训练营海报", task="poster", aspects=["1:1", "16:9", "9:16"])

# 多需求批量
batch_briefs(["海报A", "海报B", "海报C"], task="poster")
```

## 系列套图示例

```python
from scripts.series_generator import SeriesGenerator

sg = SeriesGenerator()
sg.create_series(
    master_brief="AI训练营系列视觉，科技蓝，专业商务感",
    items=[
        {"name": "主海报", "brief": "AI训练营招生主海报", "aspect": "3:4"},
        {"name": "Banner", "brief": "官网 Banner", "aspect": "16:9"},
        {"name": "朋友圈", "brief": "朋友圈推广方形图", "aspect": "1:1"},
    ],
    task="poster",
    direction="balanced"
)
```

---

## 设计编译器（核心模块）

如需单独使用设计编译器：

```python
import sys
sys.path.insert(0, "scripts")
from design_compiler import compile_prompt_package

package = compile_prompt_package(
    brief="用户需求 brief",
    task="poster",
    direction="balanced",
    aspect="3:4",
    quality="final"
)

# 返回值：
# package["design_reasoning"] — 设计意图
# package["compiled_brief"]  — 编译简报
# package["prompt"]          — 最终 prompt（用于 GPT-Image-2）
# package["settings"]         — 配置信息
```

---

## 输出文件

| 类型 | 路径 |
|------|------|
| 生成图片 | `output/{timestamp}_{brief}.png` |
| 任务归档 | `output/{timestamp}_archive.json` |
| 案例库 | `case_library/{task}/case_XXX/` |

---

## 环境要求

- Python 3.8+
- `requests` 库
- apimart.ai 的 GPT-Image-2 API Key

安装依赖：

```bash
pip install requests
```

---

## 原文来源

> 本 skill 适配自 [kangarooking/kangarooking-skills](https://github.com/kangarooking/kangarooking-skills/tree/main/multi-agent-image) 的 `multi-agent-image` 项目。
>
> 原始项目由 kangarooking 开发，面向 Hermes 运行环境，采用 Stable Diffusion / DALL-E 3 生态。
>
> 本 OpenClaw 适配版由 AI大智大通团队 完成，主要针对 GPT-Image-2 生态和 OpenClaw 运行时环境进行了重构。
>
> 详细修改清单见上方「本版本主要修改与适配」章节。
