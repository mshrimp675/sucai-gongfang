"""Tiny bilingual helper: t("中文", "English") returns the text for the current UI language."""
LANG = "en"  # "en" | "zh"; set from settings at startup and when the user switches


def set_lang(lang):
    global LANG
    LANG = "zh" if lang == "zh" else "en"


def t(zh, en):
    return zh if LANG == "zh" else en


def pick(d, key):
    """Card field in the current language: `title_en` / `title` (Chinese) style dict."""
    if LANG == "en":
        return d.get(f"{key}_en") or d.get(key, "")
    return d.get(key) or d.get(f"{key}_en", "")
