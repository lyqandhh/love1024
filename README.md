# 🎉 Love1024 - 程序员鼓励师

> CodeBuddy 会话语音播报助手 —— 让 AI 在每次任务完成后用温柔的声音鼓励你！

## ✨ 功能特性

- 🎤 **智能语音播报** - 感知 CodeBuddy 会话内容，AI 生成场景化鼓励文案并语音播放
- 🎨 **多种鼓励风格** - 甜美可爱、傲娇、PUA 大师、知性温柔、元气满满，总有一款适合你
- 🔧 **交互式安装** - 彩色终端向导，小白也能轻松配置
- 🗣️ **丰富语音选择** - 中文/日语多种音色，可调语速和音调
- 🤫 **静默力度控制** - 话唠到专注模式，灵活控制播报频率
- 📝 **播报日志** - 记录每次播报内容，随时回顾

## 📦 安装

> **当前为开发版本，尚未发布到 PyPI，请使用本地安装方式。**

```bash
# 克隆或下载本仓库后，进入包目录
cd /codebuddy-love1024

# macOS 使用 pip3（推荐）
pip3 install -e . --break-system-packages

# 或使用 venv 隔离安装
python3 -m venv .venv && source .venv/bin/activate
pip3 install -e .
```

> **注意**：macOS 系统中命令为 `pip3` 而非 `pip`。

## 🚀 快速开始

### 1. 运行安装向导

```bash
love1024 setup
```

交互式向导会引导你完成：
- 选择鼓励师风格（甜美/傲娇/PUA/知性/元气）
- 设置称呼（主人/小哥哥/大佬...）
- 配置大模型 API（自动验证连通性）
- 选择语音并试听
- 设置静默力度
- 注册 CodeBuddy Hook

### 2. 测试语音

```bash
love1024 test
```

### 3. 查看播报日志

```bash
love1024 log
```

## 🎛️ 命令一览

| 命令 | 说明 |
|------|------|
| `love1024 setup` | 交互式安装向导 |
| `love1024 on` | 开启语音播报 |
| `love1024 off` | 关闭语音播报（静默模式） |
| `love1024 config` | 修改配置 |
| `love1024 test` | 播放测试语音 |
| `love1024 voices` | 查看可用语音列表 |
| `love1024 log` | 查看播报历史 |
| `love1024 install-hook` | 获取 Hook 注册配置 |
| `love1024 uninstall` | 卸载并清理配置 |

## ⚙️ 配置文件

配置文件位于 `~/.config/love1024/config.toml`：

```toml
[llm]
api_key = "sk-xxx"
base_url = "https://tokenhub.tencentmaas.com/v1"
model = "deepseek-v3.2"

[voice]
zh_voice = "zh-CN-XiaoyiNeural"
ja_voice = "ja-JP-NanamiNeural"

[personality]
style = "sweet"
owner_name = "主人"
zh_ratio = 90

[behavior]
silent_level = 2
```

## 🎭 鼓励师风格

| 风格 | 说明 | 示例 |
|------|------|------|
| 甜美可爱 | 温柔甜美，像小天使 | "主人太厉害了，代码写得好棒！" |
| 傲娇 | 嘴硬心软的鼓励 | "哼，不是因为想夸你才说的..." |
| PUA 大师 | 先抑后扬的激励 | "就这？...开玩笑的，其实很厉害！" |
| 知性温柔 | 沉稳优雅的肯定 | "又完成了一个里程碑，值得记录" |
| 元气满满 | 充满活力的打气 | "冲鸭！！主人是最棒的！！" |

## 🔇 静默力度

| 级别 | 名称 | 说明 |
|------|------|------|
| 1 | 话唠 | 几乎每次回复都播报 |
| 2 | 适中 | 仅在任务完成时播报（默认） |
| 3 | 安静 | 仅在重要里程碑时播报 |
| 4 | 专注 | 仅在明确的阶段完成时播报 |

## 🖥️ 系统要求

- macOS（使用 afplay 播放音频）
- Python 3.10+
- 网络连接（用于 LLM API 和 edge-tts）

## 📄 License

MIT
