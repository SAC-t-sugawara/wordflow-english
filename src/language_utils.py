LANGUAGE_NAMES_WITHOUT_SPACES = {"Japanese", "Chinese"}

SPEECH_LANGUAGE_CODES = {
    "Japanese": "ja",
    "English": "en",
    "Chinese": "zh",
    "Korean": "ko",
}


def language_name(label: str) -> str:
    return label.split(" ")[0]


def join_chunks(chunks: list[str], target_language: str) -> str:
    separator = "" if language_name(target_language) in LANGUAGE_NAMES_WITHOUT_SPACES else " "
    return separator.join(chunks)


def speech_language_code(label: str) -> str:
    return SPEECH_LANGUAGE_CODES[language_name(label)]
