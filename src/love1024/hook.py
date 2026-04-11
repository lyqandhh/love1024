"""Hook 运行时入口 - CodeBuddy Stop Hook 事件处理

此模块只导入标准库和内部模块，不导入 rich/InquirerPy，确保快速启动（<1s）。
由 `love1024 hook` 子命令调用，或直接作为 Hook command 执行。
"""

import json
import sys
import os

# 内部模块延迟导入，减少 import 开销
# from love1024.transcript import extract_conversation
# from love1024.llm import ask_llm
# from love1024.tts import speak
# from love1024.prompt import build_system_prompt
# from love1024.config import load_config
# from love1024.logger import write_log


def run_hook():
    """Hook 主入口：读取 stdin → 提取会话 → LLM 分析 → 语音播报"""
    from love1024.config import load_config
    from love1024.transcript import extract_conversation
    from love1024.prompt import build_system_prompt
    from love1024.llm import ask_llm
    from love1024.tts import speak
    from love1024.logger import write_log

    # 1. 读取 stdin
    raw = sys.stdin.read()
    try:
        data = json.loads(raw)
    except Exception:
        data = {}

    session_id = data.get("session_id", "")
    transcript_path = data.get("transcript_path", "")
    cwd = data.get("cwd", "")

    # 2. 记录调用
    write_log({
        "event": "hook_called",
        "session_id": session_id,
        "transcript_path": transcript_path,
        "raw_len": len(raw),
    })

    # 3. 提取会话内容
    conversation = extract_conversation(transcript_path)
    if not conversation:
        _output_continue()
        return 0

    # 4. 加载配置
    cfg = load_config()
    llm_cfg = cfg.get("llm", {})
    voice_cfg = cfg.get("voice", {})
    personality = cfg.get("personality", {})
    behavior = cfg.get("behavior", {})

    # 开关检查：disabled 时直接跳过
    if not behavior.get("enabled", True):
        _output_continue()
        return 0

    api_key = llm_cfg.get("api_key", "")
    if not api_key:
        _output_continue()
        return 0

    # 5. 构建 System Prompt
    system_prompt = build_system_prompt(
        style=personality.get("style", "sweet"),
        owner_zh=personality.get("owner_name", "主人"),
        owner_ja=personality.get("owner_name_ja", "ご主人様"),
        zh_ratio=personality.get("zh_ratio", 90),
        silent_level=behavior.get("silent_level", 2),
        custom_prompt=personality.get("custom_prompt", ""),
    )

    # 6. 调用 LLM
    voice_text = ask_llm(
        conversation_text=conversation,
        system_prompt=system_prompt,
        api_key=api_key,
        base_url=llm_cfg.get("base_url", "https://tokenhub.tencentmaas.com/v1"),
        model=llm_cfg.get("model", "deepseek-v3.2"),
    )

    # 7. 处理 LLM 输出
    if not voice_text or voice_text.strip() == "SILENT":
        write_log({
            "session_id": session_id,
            "scene": "silent",
            "last_text": conversation[:100],
            "llm_output": voice_text,
        })
        _output_continue()
        return 0

    # 8. 解析语言、情绪参数、文案
    # 支持两种格式：
    #   新格式：zh|+10%|+5Hz|文案
    #   旧格式：zh|文案（兼容旧 preset）
    parts = voice_text.split("|")

    def _valid_rate(s: str) -> bool:
        """检查 rate 格式合法性，如 +10%、-5%、+0%"""
        s = s.strip()
        return s.endswith("%") and len(s) >= 2

    def _valid_pitch(s: str) -> bool:
        """检查 pitch 格式合法性，如 +5Hz、-2Hz、+0Hz"""
        s = s.strip()
        return s.endswith("Hz") and len(s) >= 3

    if len(parts) == 4 and _valid_rate(parts[1]) and _valid_pitch(parts[2]):
        # 新格式：zh|rate|pitch|文案
        lang = parts[0].strip().lower()
        dyn_rate = parts[1].strip()
        dyn_pitch = parts[2].strip()
        text = parts[3].strip()
    elif len(parts) == 2:
        # 旧格式：zh|文案
        lang = parts[0].strip().lower()
        dyn_rate = None
        dyn_pitch = None
        text = parts[1].strip()
    else:
        # 兜底：整体当作中文文案
        lang = "zh"
        dyn_rate = None
        dyn_pitch = None
        text = voice_text.strip()

    # 9. 根据语言选语音参数，动态值优先，无则降级到配置默认值
    if lang == "ja":
        voice = voice_cfg.get("ja_voice", "ja-JP-NanamiNeural")
        rate = dyn_rate if dyn_rate else voice_cfg.get("ja_rate", "-20%")
        pitch = dyn_pitch if dyn_pitch else voice_cfg.get("ja_pitch", "+8Hz")
    else:
        voice = voice_cfg.get("zh_voice", "zh-CN-XiaoyiNeural")
        rate = dyn_rate if dyn_rate else voice_cfg.get("zh_rate", "+0%")
        pitch = dyn_pitch if dyn_pitch else voice_cfg.get("zh_pitch", "+0Hz")

    # 10. 记录并播报
    write_log({
        "session_id": session_id,
        "cwd": cwd,
        "last_text": conversation[:100],
        "text": text,
        "voice": voice,
        "rate": rate,
        "pitch": pitch,
    })
    speak(text, voice, rate, pitch)

    _output_continue()
    return 0


def _output_continue():
    """输出 Hook 标准响应"""
    print(json.dumps({"continue": True}, ensure_ascii=False))
