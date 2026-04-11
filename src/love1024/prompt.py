"""Prompt 模板渲染器 - 从预设加载并替换占位符"""

from love1024.presets import load_preset

# SILENT 力度规则文本
SILENT_RULES = {
    1: '   - 只有在用户明确说"等一下"或"暂停"时才静默，其他情况尽量播报',
    2: "   - 仅在任务明确完成或有阶段性成果时播报，中间过程的回复静默",
    3: "   - 只有在重要里程碑（如整个阶段完成、测试全部通过、代码推送成功）时播报",
    4: '   - 除非看到非常明确的完成标志（如"全部完成"、"所有测试通过"、"部署成功"），否则都输出 SILENT',
}


def build_system_prompt(
    style: str = "sweet",
    owner_zh: str = "主人",
    owner_ja: str = "ご主人様",
    zh_ratio: int = 90,
    silent_level: int = 2,
    custom_prompt: str = "",
) -> str:
    """
    根据风格和配置生成最终的 System Prompt。
    如果指定了 custom_prompt，直接使用（仍替换占位符）。
    """
    if custom_prompt:
        template = custom_prompt
    else:
        preset = load_preset(style)
        if preset and "prompt" in preset:
            template = preset["prompt"].get("template", "")
        else:
            # 降级：使用甜美风格
            preset = load_preset("sweet")
            template = preset["prompt"]["template"] if preset else ""

    if not template:
        return ""

    ja_ratio = 100 - zh_ratio
    silent_rule = SILENT_RULES.get(silent_level, SILENT_RULES[2])

    return (
        template
        .replace("{OWNER_ZH}", owner_zh)
        .replace("{OWNER_JA}", owner_ja)
        .replace("{ZH_RATIO}", str(zh_ratio))
        .replace("{JA_RATIO}", str(ja_ratio))
        .replace("{SILENT_RULES}", silent_rule)
    )
