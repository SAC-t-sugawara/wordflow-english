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


def learning_hint(
    source_language: str,
    *,
    kind: str = "action",
    word: str = "",
) -> str:
    language = language_name(source_language)
    templates = {
        "Japanese": {
            "action": "ヒント：目標文の動作と語順に合う語を探してみましょう。",
            "meaning": f"ヒント：「{word}」では目標の意味が変わります。目標文の動作に合う語を選びましょう。",
            "retry": "ヒント：この別表現を確認できませんでした。元の文はそのままなので、もう一度試してください。",
        },
        "English": {
            "action": "Hint: look for a chunk that matches the action and word order in your goal.",
            "meaning": f"Hint: “{word}” changes the intended meaning. Look for a chunk that matches the goal.",
            "retry": "Hint: we couldn’t check that alternative. Your sentence is unchanged; try again.",
        },
        "Chinese": {
            "action": "提示：请选择符合目标句动作和语序的词块。",
            "meaning": f"提示：“{word}”会改变目标意思。请选择符合目标动作的词块。",
            "retry": "提示：暂时无法验证这个别的说法。原句没有改变，请再试一次。",
        },
        "Korean": {
            "action": "힌트: 목표 문장의 동작과 어순에 맞는 표현을 찾아보세요.",
            "meaning": f"힌트: “{word}”는 목표한 뜻이 바뀝니다. 목표 동작에 맞는 표현을 선택해 보세요.",
            "retry": "힌트: 이 다른 표현을 확인하지 못했습니다. 문장은 그대로이니 다시 시도해 보세요.",
        },
    }
    return templates.get(language, templates["English"])[kind]
