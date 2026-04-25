#!/usr/bin/env python3
"""
🚀 Multi-Agent Image — OpenClaw Setup Script
==============================================
用于 OpenClaw 环境的初始化和配置检查。

Usage:
    python3 scripts/install.py

What it does:
1. 检查 Python 依赖（requests）
2. 检查 API Key 配置
3. 创建必要的目录结构
4. 打印配置说明

注意：OpenClaw 下 skill 目录是自包含的，
无需复制到 ~/.hermes/ 目录。
"""

import os
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).parent.parent.absolute()
CONFIG_DIR = SKILL_DIR / "config"
OUTPUT_DIR = SKILL_DIR / "output"
CASE_LIBRARY_DIR = SKILL_DIR / "case_library"

def check_python_deps():
    """检查 Python 依赖"""
    print("📦 检查 Python 依赖...")
    try:
        import requests
        print("   ✅ requests 已安装")
        return True
    except ImportError:
        print("   ❌ requests 未安装")
        print("   安装方法: pip install requests")
        return False

def check_api_key():
    """检查 API Key 配置"""
    print("\n🔑 检查 API Key 配置...")

    api_key_file = CONFIG_DIR / "api_key.txt"
    api_key_template = CONFIG_DIR / "api_key.txt.template"

    if api_key_file.exists():
        content = api_key_file.read_text().strip()
        if content and content != "YOUR_API_KEY_HERE":
            print("   ✅ API Key 已配置 (config/api_key.txt)")
            return True
        else:
            print("   ⚠️ config/api_key.txt 存在但未填写 API Key")
            print(f"   请编辑 {api_key_file} 填入您的 apimart.ai API Key")
            return False
    elif api_key_template.exists():
        print(f"   ⚠️ API Key 配置文件不存在")
        print(f"   复制 {api_key_template} → {api_key_file}")
        print(f"   然后填入您的 apimart.ai API Key")
        return False
    else:
        # 回退检查环境变量
        if os.environ.get("OPENAI_API_KEY"):
            print("   ✅ API Key 已配置 (环境变量 OPENAI_API_KEY)")
            return True
        print("   ❌ 未找到 API Key 配置")
        print("   方法1: 创建 config/api_key.txt 填入 API Key")
        print("   方法2: 设置环境变量 OPENAI_API_KEY")
        return False

def create_dirs():
    """创建必要的目录"""
    print("\n📁 创建目录结构...")

    dirs = [
        ("output", OUTPUT_DIR),
        ("case_library", CASE_LIBRARY_DIR),
    ]

    # 为每种 task 类型创建子目录
    for task in ["poster", "product", "ppt", "infographic", "teaching"]:
        dirs.append((f"case_library/{task}", CASE_LIBRARY_DIR / task))

    for name, path in dirs:
        path.mkdir(parents=True, exist_ok=True)
        print(f"   ✅ {name}/")

    return True

def print_summary():
    """打印配置摘要"""
    print("\n" + "=" * 50)
    print("🎉 Multi-Agent Image 安装检查完成!")
    print("=" * 50)

    print("\n📋 配置状态:")
    print("   Python 依赖: ✅")
    print(f"   API Key: {'✅' if os.environ.get('OPENAI_API_KEY') or (CONFIG_DIR / 'api_key.txt').exists() else '❌'}")
    print(f"   目录结构: ✅")

    print("\n📂 目录结构:")
    print(f"   Skill 目录: {SKILL_DIR}")
    print(f"   输出目录: {OUTPUT_DIR}")
    print(f"   案例库: {CASE_LIBRARY_DIR}")
    print(f"   配置: {CONFIG_DIR}")

    print("\n🚀 快速开始:")
    print("   1. 确保 API Key 已配置")
    print("   2. 在 OpenClaw 中激活此 skill")
    print("   3. 描述您的图片需求即可生成")

    print("\n📖 详细文档: 见 SKILL.md")
    print()

def main():
    print("=" * 50)
    print("Multi-Agent Image — OpenClaw Setup")
    print("=" * 50)
    print(f"Skill 目录: {SKILL_DIR}\n")

    deps_ok = check_python_deps()
    api_key_ok = check_api_key()
    dirs_ok = create_dirs()

    print_summary()

    if not deps_ok:
        print("⚠️  请安装缺失的依赖后重试\n")
        sys.exit(1)

    if not api_key_ok:
        print("⚠️  请配置 API Key 后使用\n")
        sys.exit(1)

    sys.exit(0)

if __name__ == "__main__":
    main()
