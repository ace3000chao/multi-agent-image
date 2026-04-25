---
name: multi-agent-image
description: Multi-agent AI image generation workflow using GPT-Image-2 via apimart.ai. Includes internal design compiler, case library, batch generation, and style-consistent series generation. Activate when user wants poster, product, PPT, infographic, or teaching visuals.
version: "4.0.0"
author: "AI大智大通团队"
tags: ["image-generation", "gpt-image-2", "design-compiler", "batch", "series", "case-library"]
metadata:
  openclaw:
    os: ["linux", "darwin"]
    requires:
      bins: ["python3"]
      modules: ["requests"]
    config:
      api_key: "config/api_key.txt"
---

# Multi-Agent Image (OpenClaw 适配版)

## 何时使用

当用户需要以下类型的图片时激活此 skill：

- 活动海报、课程海报、社群传播图
- 商品图、广告图、电商素材
- PPT 配图、章节封面、视觉方向稿
- 信息图风格视觉、教学演示图
- 系列内容图（海报 + Banner + 朋友圈 + 详情页头图）

**不适用于：** 像素级 UI 还原、可编辑图表、精确字体输出、矢量/HTML/PPT 原生素材。

## 核心能力

| 能力 | 说明 | 默认 |
|------|------|------|
| 设计编译 | 内置 prompt 编译器，生成结构化高质量 prompt | ✅ 开启 |
| 案例库 | 自动保存生成结果，支持风格参考复用 | ✅ 开启 |
| 批量生成 | 同需求多风格 / 多比例 / 多需求批量 | 按需 |
| 系列套图 | 先母图定风格，再生成风格统一的系列图 | 按需 |
| 快速生成 | 跳过 Agent 流程，直接生成（仅用户明确要求时） | ❌ 关闭 |

## 配置

### API Key（必须）

此 skill 使用 apimart.ai 的 GPT-Image-2 接口。

**配置步骤：**

1. 访问 https://apimart.ai 注册账号并获取 API Key
2. 复制 `config/api_key.txt.template` 为 `config/api_key.txt`
3. 将 `YOUR_API_KEY_HERE` 替换为实际 API Key（只保留一行，无多余空格）

**优先级：** `config/api_key.txt` > 环境变量 `OPENAI_API_KEY`

## 核心工作流（5 阶段）

```
用户输入
    ↓
[阶段 1] Prompt 工程师
    分析需求 → 提取核心主题、风格、场景
    ↓
[阶段 2] 风格研究员
    确定 task 类型、direction、aspect、quality
    ↓
[阶段 3] 设计编译器
    将 brief 编译为结构化 prompt
    ↓
[阶段 4] GPT-Image-2 生成
    提交任务 → 轮询 → 下载图片
    ↓
[阶段 5] 质量审核 + 归档
    自动评分 → 保存到案例库
```

### 各阶段说明

#### 阶段 1：Prompt 工程师

分析用户需求，输出结构化信息：

```json
{
  "core_subject": "核心主体",
  "communication_goal": "传达目标",
  "style_hint": "风格倾向（可选）",
  "special_reqs": ["特殊要求列表"],
  "optimized_brief": "精炼后的 brief"
}
```

#### 阶段 2：风格研究员

根据 brief 确定生成参数：

| 参数 | 选项 | 说明 |
|------|------|------|
| task | poster / product / ppt / infographic / teaching | 任务类型 |
| direction | conservative / balanced / bold | 风格方向 |
| aspect | 1:1 / 3:4 / 4:3 / 16:9 / 9:16 等 | 图片比例 |
| quality | draft / final / premium | 质量级别 |

**默认比例：**
- poster → 3:4
- product → 1:1
- ppt → 16:9
- infographic → 4:3
- teaching → 16:9

#### 阶段 3：设计编译器

调用内置 `design_compiler.py`，产出三层结构：

1. `design_reasoning`：设计意图（受众、视觉系统、构图策略等）
2. `compiled_brief`：压缩后的设计简报
3. `prompt`：最终喂给 GPT-Image-2 的高质量 prompt

**Python 调用方式：**

```python
import sys
sys.path.insert(0, "scripts")
from design_compiler import compile_prompt_package

package = compile_prompt_package(
    brief="用户 brief",
    task="poster",        # poster | product | ppt | infographic | teaching
    direction="balanced", # conservative | balanced | bold
    aspect="3:4",         # 支持多种比例
    quality="final"       # draft | final | premium
)
# package["prompt"] → 最终 prompt
# package["settings"] → 模型、尺寸等配置
```

#### 阶段 4：GPT-Image-2 生成

调用 `gpt_image2_generator.py`：

```python
import sys
sys.path.insert(0, "scripts")
from gpt_image2_generator import generate_image

result = generate_image(
    prompt=package["prompt"],
    size="3:4",  # 使用 compiled 的 aspect
    save_dir="output/"
)
# result["status"] == "success" 时：
# result["filepath"] → 本地文件路径
# result["url"] → 临时下载链接（24h 有效）
```

#### 阶段 5：质量审核 + 归档

- 质量评分（1-10）
- 自动保存到案例库（按 task 类型分类）
- 元数据归档（prompt、参数、评分）

## 可选功能

### 案例库

自动保存生成结果，支持风格参考复用（图生图）。

**案例库目录：** `case_library/{task}/case_XXX/`

**功能：**
- `list_cases(task)` — 列出案例
- `search_cases(keyword)` — 关键词搜索
- `add_case(image_path, metadata)` — 添加案例
- `get_case_image_path(case_id)` — 获取案例图片路径

### 批量生成

**同需求多风格：**

```python
from batch_generator_v2 import batch_styles
batch_styles("AI训练营海报", task="poster")
# 生成 conservative / balanced / bold 三个版本
```

**同需求多比例：**

```python
from batch_generator_v2 import batch_aspects
batch_aspects("AI训练营海报", task="poster", aspects=["1:1", "16:9", "9:16"])
```

**多需求批量：**

```python
from batch_generator_v2 import batch_briefs
batch_briefs(["海报A", "海报B", "海报C"], task="poster")
```

### 系列套图

先生成母图确定 visual_system，再生成风格统一的子图。

```python
from series_generator import SeriesGenerator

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

### 快速生成模式

**⚠️ 非默认，仅用户明确要求时使用。**

跳过 Agent 分析流程，直接生成。适合快速预览。

```python
from quick_start import generate
generate("赛博朋克猫咪黑客")
```

## 交互式两阶段生成

适合需要用户确认的场景：

```python
from interactive_run import prepare, execute

# 阶段 1：展示案例选择
text = prepare("帮我做张 AI 训练营海报", task="poster")
# 将 text 展示给用户

# 阶段 2：用户回复后执行
result = execute("帮我做张 AI 训练营海报", user_choice="1", task="poster")
# user_choice: "1"/"2" → 选案例 | "n" → 不用案例 | "y" → 确认
```

## 输出文件

| 类型 | 路径 |
|------|------|
| 生成图片 | `output/{timestamp}_{brief}.png` |
| 任务元数据 | `output/{timestamp}_archive.json` |
| 案例库 | `case_library/{task}/case_XXX/` |

## API Key 配置模板

```
config/api_key.txt.template:
# 获取地址: https://apimart.ai
# 复制为 api_key.txt 后填入 API Key
```

## 版本历史

- v3.0.0 — 内置设计编译器，移除外部依赖
- v4.0.0 — 适配 OpenClaw，API Key 配置内化，案例库/批量/系列保留为可选
