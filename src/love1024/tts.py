"""语音合成与播放引擎 - 支持 edge-tts 和 Qwen3-TTS (MLX)"""

import subprocess
import tempfile
import shutil
import os


# ─────────────────────────────────────────────
# Qwen3-TTS MLX 单例管理（避免重复加载模型）
# ─────────────────────────────────────────────
_qwen3_model = None
_qwen3_model_id = None


def _get_qwen3_model(model_id: str):
    """延迟加载 Qwen3-TTS MLX 模型（单例，进程内复用）"""
    global _qwen3_model, _qwen3_model_id
    if _qwen3_model is not None and _qwen3_model_id == model_id:
        return _qwen3_model

    from mlx_audio.tts.utils import load_model as mlx_load_model
    _qwen3_model = mlx_load_model(model_id)
    _qwen3_model_id = model_id
    return _qwen3_model


def check_qwen3_tts() -> bool:
    """检查 Qwen3-TTS (MLX) 是否可用"""
    try:
        import mlx.core as mx
        if not mx.metal.is_available():
            return False
        import mlx_audio  # noqa: F401
        return True
    except ImportError:
        return False


def get_qwen3_speakers() -> list[dict]:
    """Qwen3-TTS CustomVoice 可用说话人"""
    return [
        {"name": "Vivian", "lang": "中文", "desc": "明亮年轻女性"},
        {"name": "Serena", "lang": "中文", "desc": "温柔女性"},
        {"name": "Uncle_Fu", "lang": "中文", "desc": "低沉成熟男性"},
        {"name": "Dylan", "lang": "中文", "desc": "北京口音男性"},
        {"name": "Eric", "lang": "中文", "desc": "四川口音男性"},
        {"name": "Ryan", "lang": "英文", "desc": "节奏感男性"},
        {"name": "Aiden", "lang": "英文", "desc": "阳光男性"},
        {"name": "Ono_Anna", "lang": "日文", "desc": "活泼女性"},
        {"name": "Sohee", "lang": "韩文", "desc": "温暖女性"},
    ]


QWEN3_MODELS = [
    {"name": "mlx-community/Qwen3-TTS-12Hz-0.6B-CustomVoice-8bit", "desc": "0.6B 8bit（轻量，推荐）"},
    {"name": "mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-8bit", "desc": "1.7B 8bit（更佳音质）"},
    {"name": "mlx-community/Qwen3-TTS-12Hz-0.6B-CustomVoice-bf16", "desc": "0.6B bf16（高精度）"},
    {"name": "mlx-community/Qwen3-TTS-12Hz-1.7B-CustomVoice-bf16", "desc": "1.7B bf16（最佳音质）"},
]


# ─────────────────────────────────────────────
# edge-tts 引擎
# ─────────────────────────────────────────────

def speak_edge(
    text: str,
    voice: str = "zh-CN-XiaoyiNeural",
    rate: str = "+0%",
    pitch: str = "+0Hz",
    timeout: int = 15,
) -> bool:
    """使用 edge-tts 合成语音并用 afplay 播放（异步）"""
    tmp = tempfile.mktemp(suffix=".mp3")
    try:
        result = subprocess.run(
            ["edge-tts", "--voice", voice, "--rate", rate, "--pitch", pitch,
             "--text", text, "--write-media", tmp],
            timeout=timeout,
            capture_output=True,
        )
        if result.returncode == 0:
            subprocess.Popen(["afplay", tmp])
            return True
        return False
    except Exception:
        return False


def preview_edge(
    text: str,
    voice: str = "zh-CN-XiaoyiNeural",
    rate: str = "+0%",
    pitch: str = "+0Hz",
) -> bool:
    """edge-tts 预览（同步播放，等待完成）"""
    tmp = tempfile.mktemp(suffix=".mp3")
    try:
        result = subprocess.run(
            ["edge-tts", "--voice", voice, "--rate", rate, "--pitch", pitch,
             "--text", text, "--write-media", tmp],
            timeout=15,
            capture_output=True,
        )
        if result.returncode != 0:
            return False
        subprocess.run(["afplay", tmp], timeout=30)
        return True
    except Exception:
        return False


# ─────────────────────────────────────────────
# Qwen3-TTS MLX 引擎
# ─────────────────────────────────────────────

def speak_qwen3(
    text: str,
    model_id: str = "mlx-community/Qwen3-TTS-12Hz-0.6B-CustomVoice-8bit",
    speaker: str = "Vivian",
    instruct: str = "",
) -> bool:
    """使用 Qwen3-TTS MLX 合成语音并播放（异步）"""
    try:
        import mlx.core as mx
        import numpy as np
        import soundfile as sf

        model = _get_qwen3_model(model_id)
        results = model.generate_custom_voice(
            text=text,
            speaker=speaker,
            instruct=instruct,
            verbose=False,
        )

        audio_parts = []
        for result in results:
            audio_parts.append(result.audio)

        if not audio_parts:
            return False

        audio = mx.concatenate(audio_parts, axis=0)
        audio_np = np.array(audio.tolist(), dtype=np.float32)

        tmp = tempfile.mktemp(suffix=".wav")
        sf.write(tmp, audio_np, model.sample_rate)
        subprocess.Popen(["afplay", tmp])
        return True
    except Exception:
        return False


def preview_qwen3(
    text: str,
    model_id: str = "mlx-community/Qwen3-TTS-12Hz-0.6B-CustomVoice-8bit",
    speaker: str = "Vivian",
    instruct: str = "",
) -> bool:
    """Qwen3-TTS MLX 预览（同步播放，等待完成）"""
    try:
        import mlx.core as mx
        import numpy as np
        import soundfile as sf

        model = _get_qwen3_model(model_id)
        results = model.generate_custom_voice(
            text=text,
            speaker=speaker,
            instruct=instruct,
            verbose=False,
        )

        audio_parts = []
        for result in results:
            audio_parts.append(result.audio)

        if not audio_parts:
            return False

        audio = mx.concatenate(audio_parts, axis=0)
        audio_np = np.array(audio.tolist(), dtype=np.float32)

        tmp = tempfile.mktemp(suffix=".wav")
        sf.write(tmp, audio_np, model.sample_rate)
        subprocess.run(["afplay", tmp], timeout=60)
        return True
    except Exception:
        return False


# ─────────────────────────────────────────────
# 统一接口（根据引擎自动分发）
# ─────────────────────────────────────────────

def speak(
    text: str,
    voice: str = "zh-CN-XiaoyiNeural",
    rate: str = "+0%",
    pitch: str = "+0Hz",
    timeout: int = 15,
    engine: str = "edge-tts",
    qwen3_model: str = "mlx-community/Qwen3-TTS-12Hz-0.6B-CustomVoice-8bit",
    qwen3_speaker: str = "Vivian",
    qwen3_instruct: str = "",
) -> bool:
    """统一语音合成接口，根据 engine 参数分发到对应引擎"""
    if engine == "qwen3-tts":
        return speak_qwen3(text, qwen3_model, qwen3_speaker, qwen3_instruct)
    else:
        return speak_edge(text, voice, rate, pitch, timeout)


def preview_voice(
    text: str,
    voice: str = "zh-CN-XiaoyiNeural",
    rate: str = "+0%",
    pitch: str = "+0Hz",
    engine: str = "edge-tts",
    qwen3_model: str = "mlx-community/Qwen3-TTS-12Hz-0.6B-CustomVoice-8bit",
    qwen3_speaker: str = "Vivian",
    qwen3_instruct: str = "",
) -> bool:
    """统一预览接口"""
    if engine == "qwen3-tts":
        return preview_qwen3(text, qwen3_model, qwen3_speaker, qwen3_instruct)
    else:
        return preview_edge(text, voice, rate, pitch)


# ─────────────────────────────────────────────
# edge-tts 语音列表（保留原有功能）
# ─────────────────────────────────────────────

def list_voices(lang_filter: str = "") -> list[dict]:
    """列出 edge-tts 可用语音"""
    try:
        result = subprocess.run(
            ["edge-tts", "--list-voices"],
            capture_output=True,
            text=True,
            timeout=15,
        )
        if result.returncode != 0:
            return []

        voices = []
        for line in result.stdout.strip().split("\n"):
            if not line.strip():
                continue
            parts = line.split()
            if len(parts) >= 2 and parts[0] == "Name:":
                voice_name = parts[1]
                if not lang_filter or voice_name.startswith(lang_filter):
                    voices.append({"name": voice_name})
        return voices
    except Exception:
        return []


def get_zh_ja_voices() -> list[str]:
    """获取中文和日语 edge-tts 语音列表"""
    try:
        result = subprocess.run(
            ["edge-tts", "--list-voices"],
            capture_output=True,
            text=True,
            timeout=15,
        )
        if result.returncode != 0:
            return []

        voices = []
        for line in result.stdout.strip().split("\n"):
            parts = line.split()
            if len(parts) >= 2 and parts[0] == "Name:":
                name = parts[1]
                if name.startswith("zh-CN") or name.startswith("ja-JP"):
                    voices.append(name)
        return voices
    except Exception:
        return []


def check_edge_tts() -> bool:
    """检查 edge-tts 是否可用"""
    return shutil.which("edge-tts") is not None


def check_afplay() -> bool:
    """检查 afplay 是否可用（macOS）"""
    return shutil.which("afplay") is not None
