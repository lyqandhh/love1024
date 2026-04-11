"""语音合成与播放引擎 - 封装 edge-tts + afplay"""

import subprocess
import tempfile
import shutil


def speak(
    text: str,
    voice: str = "zh-CN-XiaoyiNeural",
    rate: str = "+0%",
    pitch: str = "+0Hz",
    timeout: int = 15,
) -> bool:
    """
    使用 edge-tts 合成语音并用 afplay 播放。
    返回是否成功。
    """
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


def preview_voice(
    text: str,
    voice: str = "zh-CN-XiaoyiNeural",
    rate: str = "+0%",
    pitch: str = "+0Hz",
) -> bool:
    """预览语音效果（同步播放，等待完成）"""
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


def list_voices(lang_filter: str = "") -> list[dict]:
    """
    列出可用语音。
    lang_filter: 语言过滤，如 "zh-CN"、"ja-JP"，空则返回全部。
    """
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
            # 格式: "Name: zh-CN-XiaoxiaoNeural\nGender: Female\n..."
            # edge-tts --list-voices 输出每行一个属性
            parts = line.split()
            if len(parts) >= 2 and parts[0] == "Name:":
                voice_name = parts[1]
                if not lang_filter or voice_name.startswith(lang_filter):
                    voices.append({"name": voice_name})
        return voices
    except Exception:
        return []


def get_zh_ja_voices() -> list[str]:
    """获取中文和日语语音列表"""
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
