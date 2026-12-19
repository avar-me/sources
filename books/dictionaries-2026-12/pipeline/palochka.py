"""Palochka normalization, copied verbatim from sources/src/build_site.py
(normalize_palochka) so the pipeline applies the project's own rule."""

_PALOCHKA_GLYPHS = set("\u04C0\u04CF|\u01C0")  # Ӏ ӏ | ǀ

_LATIN_LOOKALIKES = set("Iil")

_DIGRAPH_BASE_UP = set("ТГКХЦЧ")

_DIGRAPH_BASE_LO = set("тгкхцч")

_ROMAN_BASE = set("Х")

_ROMAN_ALLOWED = _ROMAN_BASE | _PALOCHKA_GLYPHS | _LATIN_LOOKALIKES | {"1"}

def _is_wordish(ch: str) -> bool:
    return ch.isalnum() or ch in _PALOCHKA_GLYPHS

def normalize_palochka(text: str) -> str:
    """Привести палочку к каноническому виду по правилам из CLAUDE.md.

    1. Палочка допускается только внутри диграфа (после т/г/к/х/ц/ч).
    2. Регистр палочки = регистр базы (строчная ӏ U+04CF / заглавная Ӏ U+04C0).
    Палочка-глиф вне диграфа → цифра «1». Латиница I/i/l внутри диграфа → палочка;
    вне диграфа около цифры → «1»; иначе остаётся как есть.
    3. Римские числа (ХIХ, ХII, ...) — отдельная категория: если целое «слово»
    (кроме отделяющих пробелов/пунктуации) состоит только из «Х» и
    палочка-подобных символов, это не диграф, а римское число — «единицы»
    внутри него становятся латинской «I» («римская палочка»), а не аварской
    палочкой и не цифрой; «Х» не трогаем.
    """
    chars = list(text)
    n = len(chars)

    token_end_from_start: dict[int, int] = {}
    token_start: int | None = None
    for i, ch in enumerate(chars):
        if _is_wordish(ch):
            if token_start is None:
                token_start = i
        else:
            if token_start is not None:
                token_end_from_start[token_start] = i
                token_start = None
    if token_start is not None:
        token_end_from_start[token_start] = n

    out: list[str] = []
    idx = 0
    while idx < n:
        end = token_end_from_start.get(idx)
        if end is not None:
            token = chars[idx:end]
            if len(token) >= 2 and "Х" in token and all(c in _ROMAN_ALLOWED for c in token):
                out.extend("Х" if c == "Х" else "I" for c in token)
                idx = end
                continue
        ch = chars[idx]
        if ch in _PALOCHKA_GLYPHS or ch in _LATIN_LOOKALIKES or ch == "1":
            prev_ch = chars[idx - 1] if idx > 0 else ""
            if prev_ch in _DIGRAPH_BASE_UP:
                out.append("\u04C0")
                idx += 1
                while idx < n and (
                    chars[idx] in _PALOCHKA_GLYPHS
                    or chars[idx] in _LATIN_LOOKALIKES
                    or chars[idx] == "1"
                ):
                    idx += 1
                continue
            if prev_ch in _DIGRAPH_BASE_LO:
                out.append("\u04CF")
                idx += 1
                while idx < n and (
                    chars[idx] in _PALOCHKA_GLYPHS
                    or chars[idx] in _LATIN_LOOKALIKES
                    or chars[idx] == "1"
                ):
                    idx += 1
                continue
            if ch == "1":
                out.append("1")
                idx += 1
                continue
            if ch in _PALOCHKA_GLYPHS:
                out.append("1")
                idx += 1
                continue
            run_start = idx
            while idx < n and chars[idx] in _LATIN_LOOKALIKES:
                idx += 1
            after_ch = chars[idx] if idx < n else ""
            if prev_ch.isdigit() or after_ch.isdigit():
                # Приклеено к цифре (199I → 1991) — это ошибка типиста, не римское число.
                out.extend(["1"] * (idx - run_start))
            else:
                # Латиница среди кириллицы/пунктуации без цифр рядом — либо
                # иноязычное слово, либо римское число (том I, глава II, Осман I).
                # В обоих случаях букву не трогаем, а не заменяем на «1».
                out.extend(chars[run_start:idx])
        else:
            out.append(ch)
            idx += 1
    return "".join(out)



# ---------------------------------------------------------------------------
# Pipeline-side wrapper around the repository rule above.
# ---------------------------------------------------------------------------
import re as _re

# Latin vowels with an acute accent that OCR produced instead of a Cyrillic
# vowel + combining acute (U+0301), the form used elsewhere in these books.
_LATIN_ACCENTED = {
    "Á": "А́", "á": "а́", "É": "Е́", "é": "е́",
    "Ó": "О́", "ó": "о́", "Ú": "У́", "ú": "у́",
    "Ý": "У́", "ý": "у́", "Í": "И́", "í": "и́",
    "ë": "ё", "Ë": "Ё",
}
_LATIN_ACCENT_RE = _re.compile("[" + "".join(_LATIN_ACCENTED) + "]")
# Initials of the "ХӀ. ХӀажиев" kind: base letter + palochka + period. The
# repository rule would read the bare "ХӀ" as a Roman numeral.
_INITIAL_RE = _re.compile(r"(?<![\w])([ТГКХЦЧ])[ӀӏIl1|ǀ]+(?=\.|\s+[А-ЯЁ][а-яёӀӏ]{2,}|\s+[тгкхцч][ӀӏIl1|ǀ](?!\w))")
# A letter-section heading such as «ХӀ» is a digraph, not a Roman numeral.
_QUOTED_LETTER_RE = _re.compile(r"(?<=[«\"])([ТГКХЦЧ])[ӀӏIl1|ǀ]+(?=[»\"])")
_PARA_LETTER_RE = _re.compile(r"(?<=<p>)([ТГКХЦЧ])[ӀӏIl1|ǀ]+(?=</p>)")

# A palochka glyph glued to a letter that cannot carry one (not т г к х ц ч):
# OCR noise inside a word, not a digit and not a digraph.
_STRAY_RE = _re.compile(r"(?<=[А-Яа-яЁё])(?<![ТГКХЦЧтгкхцч])[Ӏӏǀ]+")


def normalize_text(text: str) -> str:
    """Latin accented vowels -> Cyrillic + combining acute, then the
    repository's palochka rule (case follows the base letter, doubled
    palochkas collapse), with initials protected from the Roman-numeral
    reading and stray palochkas inside words removed instead of turned
    into a digit."""
    text = _LATIN_ACCENT_RE.sub(lambda m: _LATIN_ACCENTED[m.group(0)], text)
    text = _STRAY_RE.sub("", text)
    held: list[str] = []

    def hold(m):
        held.append(m.group(1))
        return "" + str(len(held) - 1) + ""

    text = _INITIAL_RE.sub(hold, text)
    text = _QUOTED_LETTER_RE.sub(hold, text)
    text = _PARA_LETTER_RE.sub(hold, text)
    # A combining acute would split a word into separate tokens for the
    # repository rule ("ЖАНА\u0301ХӀ" -> token "ХӀ" -> read as a Roman
    # numeral); keep the word whole with a stand-in letter while it runs.
    text = text.replace("\u0301", "\u0473")
    text = normalize_palochka(text).replace("\u0473", "\u0301")
    return _re.sub("(\\d+)", lambda m: held[int(m.group(1))] + "Ӏ", text)
