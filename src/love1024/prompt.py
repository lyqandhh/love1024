"""Prompt 模板渲染器 - 从预设加载并替换占位符"""

from love1024.presets import load_preset

# SILENT 力度规则文本
SILENT_RULES = {
    1: '   - 只有在用户明确说"等一下"或"暂停"时才静默，其他情况尽量播报',
    2: "   - 仅在任务明确完成或有阶段性成果时播报，中间过程的回复静默",
    3: "   - 只有在重要里程碑（如整个阶段完成、测试全部通过、代码推送成功）时播报",
    4: '   - 除非看到非常明确的完成标志（如"全部完成"、"所有测试通过"、"部署成功"），否则都输出 SILENT',
}

# edge-tts 语音情绪参数说明
VOICE_PARAM_RULES_EDGE = """语音情绪参数说明（根据内容情绪自行选择合适值）：
- rate（语速）：范围 -20% 到 +25%，正数更快/兴奋，负数更慢/温柔
- pitch（音调）：范围 -5Hz 到 +12Hz，正数更高亢/开心，负数更低沉/平静
- 参考区间：
  - 兴奋/重大成果：rate +10%~+20%，pitch +6Hz~+10Hz
  - 平静/普通完成：rate +0%~+5%，pitch +0Hz~+3Hz
  - 温柔/修复问题：rate -5%~+0%，pitch +2Hz~+5Hz"""

# Qwen3-TTS 语气指令说明
VOICE_PARAM_RULES_QWEN3 = """语音情绪指令说明（根据内容情绪用自然语言描述语气）：
- instruct（语气指令）：用一句简短的中文描述朗读时的语气和情感
- 参考示例：
  - 兴奋/重大成果："用非常兴奋激动的语气，语速偏快"
  - 甜美/普通完成："用温柔甜美的语气"
  - 温柔/修复问题："用轻柔关怀的语气，语速稍慢"
  - 傲娇/嘴硬心软："用傲娇不屑但暗含关心的语气"
  - 元气/打气："用充满活力、热情洋溢的语气"
  - 撒娇/台湾腔："用软糯撒娇的语气，尾音上扬"
- 指令要简短（10字以内），只描述语气情感，不要重复文案内容"""

# edge-tts 输出格式补丁（追加到模板末尾，替换原有格式说明）
OUTPUT_FORMAT_PATCH_EDGE = ""

# Qwen3-TTS 输出格式补丁（替换模板中的格式和示例）
OUTPUT_FORMAT_PATCH_QWEN3 = """

【重要】输出格式已变更为 Qwen3-TTS 模式：
- 输出格式：`语言|语气指令|文案`，语言只填 `zh` 或 `ja`。如需静默则只输出 SILENT。
- 语气指令：用简短中文描述朗读语气（如"用开心的语气"），不要写 rate/pitch 数值。
- 忽略模板中所有 rate/pitch 相关的示例格式，统一使用新格式。

正确示例：
- zh|用兴奋的语气|太棒了，测试全通过啦~
- zh|用温柔关怀的语气|辛苦了，Bug终于修好了~
- ja|甘えた声で|テスト全部通った♪ すごいです！
- SILENT"""


def build_system_prompt(
    style: str = "sweet",
    owner_zh: str = "主人",
    owner_ja: str = "ご主人様",
    zh_ratio: int = 90,
    silent_level: int = 2,
    custom_prompt: str = "",
    tts_engine: str = "edge-tts",
) -> str:
    """
    根据风格和配置生成最终的 System Prompt。
    tts_engine: "edge-tts" 或 "qwen3-tts"，决定注入不同的格式规则。
    """
    if custom_prompt:
        template = custom_prompt
    else:
        preset = load_preset(style)
        if preset and "prompt" in preset:
            template = preset["prompt"].get("template", "")
        else:
            preset = load_preset("sweet")
            template = preset["prompt"]["template"] if preset else ""

    if not template:
        return ""

    ja_ratio = 100 - zh_ratio
    silent_rule = SILENT_RULES.get(silent_level, SILENT_RULES[2])

    # 根据 TTS 引擎选择参数规则
    if tts_engine in ("qwen3-tts", "qwen3-cloud"):
        voice_param_rules = VOICE_PARAM_RULES_QWEN3
        output_patch = OUTPUT_FORMAT_PATCH_QWEN3
    else:
        voice_param_rules = VOICE_PARAM_RULES_EDGE
        output_patch = OUTPUT_FORMAT_PATCH_EDGE

    result = (
        template
        .replace("{OWNER_ZH}", owner_zh)
        .replace("{OWNER_JA}", owner_ja)
        .replace("{ZH_RATIO}", str(zh_ratio))
        .replace("{JA_RATIO}", str(ja_ratio))
        .replace("{SILENT_RULES}", silent_rule)
        .replace("{VOICE_PARAM_RULES}", voice_param_rules)
    )

    # 追加输出格式补丁
    if output_patch:
        result += output_patch

    return result
