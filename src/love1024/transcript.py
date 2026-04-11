"""会话内容提取器 - 解析 CodeBuddy transcript 文件"""

import json
import os


def get_recent_messages_text(msg_dir: str, max_chars: int = 2000) -> str:
    """
    提取最近几条消息的文本内容，拼接后不超过 max_chars。
    msg_dir: transcript index.json 同级的 messages/ 目录
    """
    try:
        all_files = [
            f for f in os.listdir(msg_dir)
            if f.endswith(".json") and not f.startswith(".")
        ]
        files = sorted(
            all_files,
            key=lambda f: os.path.getmtime(os.path.join(msg_dir, f)),
            reverse=True,
        )
        parts = []
        total = 0
        for fname in files[:15]:
            try:
                with open(os.path.join(msg_dir, fname), encoding="utf-8", errors="ignore") as fh:
                    d = json.loads(fh.read())
                role = d.get("role", "")
                if role not in ("assistant", "user"):
                    continue
                m = json.loads(d.get("message", "{}"))
                texts = [
                    c.get("text", "")
                    for c in m.get("content", [])
                    if c.get("type") == "text"
                ]
                text = "\n".join(texts).strip()
                if not text:
                    continue
                chunk = f"[{role}]: {text[:500]}\n"
                parts.append(chunk)
                total += len(chunk)
                if total >= max_chars:
                    break
            except Exception:
                pass
        parts.reverse()
        return "\n".join(parts)
    except Exception:
        return ""


def is_orchestrator_session(msg_dir: str) -> bool:
    """判断是否为编排器主会话（含 rules/teammate-message）"""
    try:
        all_files = [
            f for f in os.listdir(msg_dir)
            if f.endswith(".json") and not f.startswith(".")
        ]
        oldest = sorted(
            all_files,
            key=lambda f: os.path.getmtime(os.path.join(msg_dir, f)),
        )
        first_content = ""
        for f in oldest[:3]:
            with open(os.path.join(msg_dir, f), encoding="utf-8", errors="ignore") as fh:
                first_content += fh.read()
        return (
            "<teammate-message>" in first_content
            or "requestedrules" in first_content.lower()
            or "agent_requestable_workspace_rules" in first_content.lower()
        )
    except Exception:
        return False


def extract_conversation(transcript_path: str) -> str:
    """
    从 transcript_path (index.json) 中提取最近对话文本。
    返回空字符串表示无内容。
    """
    if not transcript_path or not os.path.exists(transcript_path):
        return ""

    transcript_dir = os.path.dirname(transcript_path)
    msg_dir = os.path.join(transcript_dir, "messages")

    if not os.path.isdir(msg_dir):
        return ""

    return get_recent_messages_text(msg_dir)
