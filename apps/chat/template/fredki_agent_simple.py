"""
@project: FredKI
@Author: LERNSTEINE®
@file: fredki_agent_simple.py
@date: 2026/12/23
@desc: FredKI-Anpassungen für einfache Agenten, getrennt vom MaxKB-Code.

MaxKB baut den Workflow eines einfachen Agenten in chat/template/agent_simple.py.
Diese Datei bleibt unverändert (damit „Sync fork“ ohne Konflikte läuft). FredKI
ruft den MaxKB-Baustein auf und passt das Ergebnis danach an:
- Schutz vor leeren Prompts (z. B. aus v2 übernommene Agenten ohne Frageoptimierungs-Prompt)
- deutsche Namen der Workflow-Schritte und passende Verweise ({{Start.question}} usw.)
"""

import copy

from chat.template.agent_simple import build_workflow as maxkb_build_workflow

# Chinesische Schrittnamen aus MaxKB → deutsche FredKI-Namen
STEP_NAMES = {
    "基本信息": "Basisinformationen",
    "开始": "Start",
    "知识库检索": "Wissensabfrage",
    "判断器": "Bedingung",
    "判断器1": "Bedingung 1",
    "判断器2": "Bedingung 2",
    "指定回复": "Feste Antwort",
    "指定回复1": "Feste Antwort 1",
    "AI 对话": "KI-Antwort",
    "AI 对话1": "KI-Antwort ohne Wissenstreffer",
    "问题优化": "Frageoptimierung",
    "变量聚合": "Variablen zusammenführen",
}
# Sonstige Beschriftungen im Workflow
LABELS = {
    "长期记忆": "Langzeitgedächtnis",
}
_NAME_KEYS = ("stepName", "node_name")


def _with_safe_prompts(application):
    """Kopie der Anwendung, bei der fehlende Prompts nicht zum Absturz führen."""
    safe = copy.copy(application)
    if not getattr(safe, "problem_optimization_prompt", None):
        safe.problem_optimization_prompt = "{question}"
    model_setting = dict(getattr(safe, "model_setting", None) or {})
    if not model_setting.get("no_references_prompt"):
        model_setting["no_references_prompt"] = "{question}"
    if model_setting.get("system") is None:
        model_setting["system"] = ""
    safe.model_setting = model_setting
    return safe


def _translate(value, key=None):
    if isinstance(value, dict):
        return {k: _translate(v, k) for k, v in value.items()}
    if isinstance(value, list):
        return [_translate(v) for v in value]
    if isinstance(value, str):
        if key in _NAME_KEYS and value in STEP_NAMES:
            return STEP_NAMES[value]
        if key == "label" and value in LABELS:
            return LABELS[value]
        for old, new in STEP_NAMES.items():
            if "{{" + old + "." in value:
                value = value.replace("{{" + old + ".", "{{" + new + ".")
        return value
    return value


def build_workflow(application):
    return _translate(maxkb_build_workflow(_with_safe_prompts(application)))
