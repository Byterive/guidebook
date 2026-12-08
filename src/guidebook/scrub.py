"""Scrub secrets, tokens, private absolute paths, emails and account IDs from text before it is stored or written to a page.
A safety net, not a guarantee: it catches common shapes only."""
import re
from functools import lru_cache

# Each kind of key block ends only at its own END line: (first line, last line). PEM is first and its rule runs first, so
# another kind's block cannot swallow a PEM first line.
_KINDS = [
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"-----END [A-Z ]*PRIVATE KEY-----"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY BLOCK-----", r"-----END [A-Z ]*PRIVATE KEY BLOCK-----"),
    (r"---- BEGIN SSH2 [A-Z ]*PRIVATE KEY ----", r"---- END SSH2 [A-Z ]*PRIVATE KEY ----"),
    (r"PuTTY-User-Key-File-\d+:", r"Private-(?:MAC|Hash):[ \t]*[0-9a-fA-F]*"),
]
_KEY_GONE = "[removed: private key]"
_BEGIN = re.compile("|".join(begin for begin, _ in _KINDS))
_WHOLE_BLOCK = re.compile("|".join(rf"(?:{begin}[\s\S]*?{end})" for begin, end in _KINDS))
_MARKS = r"[ \t]*(?:(?:>|\||(?://|--|[-*+;]|(?<=[ \t])#+|\d+[.)])(?=[ \t]))[ \t]*)*"     # quote, table, list and comment marks; "#" at the line start is a heading
_LINE_END = r"[ \t]*\|?[ \t\r]*"
_B64_LINE = re.compile(_MARKS + r"([A-Za-z0-9+/=]+)" + _LINE_END)
_KEY_HEADERS = r"(?:Proc-Type|DEK-Info|Version|Comment|Subject|Charset|Hash|MessageID|Encryption|Key-Derivation|Argon2-[A-Za-z]+|Public-Lines|Private-Lines)"
_KEY_LINE = re.compile(_MARKS + rf"(?:[A-Za-z0-9+/=]+|{_KEY_HEADERS}: .*?)?" + _LINE_END      # base64, a known header, or empty
                       + r"|[ \t>]*[A-Za-z0-9-]+: .*\r?")                                    # any header, only without list or comment marks
_PLAIN_WORD = re.compile(r"[A-Za-z]?[a-z]*|[A-Z]+")

RULES = [("private-key", re.compile(rf"{begin}[\s\S]*?(?:{end}|$)"), _KEY_GONE) for begin, end in _KINDS] + [
    ("token", re.compile(r"\b(?:sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]{10,})\b"), "[removed: token]"),
    ("bearer", re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/=-]{16,}"), "Bearer [removed]"),
    ("assignment", re.compile(r"(?i)\b((?:password|passwd|secret|api[_-]?key|token|access[_-]?key)\s*[:=]\s*)(?!\[removed)[^\s'\",;]{4,}"), r"\1[removed]"),
    ("email", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[email removed]"),
    ("path", re.compile(r"(?:[A-Za-z]:[\\/]+Users[\\/]+|/Users/|/home/)[^\\/\s'\"]+"), "[user folder]"),
    ("account-id", re.compile(r"(?i)\b(account(?:[ _-]?id)?\s*[:=#]?\s*)\d{10,}\b"), r"\1[removed]"),
]


def scrub(text: str):
    """Return (clean text, sorted list of rule names that fired)."""
    fired = set()
    for name, rx, repl in RULES:
        text, n = rx.subn(repl, text)
        if n:
            fired.add(name)
    return text, sorted(fired)


def _key_text(line, in_key):
    """The key text a line holds, or "". Right after a long key line a short one counts too (the last line of a key),
    unless it is an ordinary word."""
    m = _B64_LINE.fullmatch(line)
    if not m:
        return ""
    run = m[1]
    short_tail = in_key and len(run) >= 4 and not _PLAIN_WORD.fullmatch(run)
    return run if len(run) >= 16 or short_tail else ""


@lru_cache(maxsize=8)      # asked once per fact, for the same file
def key_strings(text: str) -> frozenset:
    """The lines of private key text in a whole file: inside a block, and, when a block has no END line, every later line
    that looks like key text. The caller removes these from whatever it takes out of the file."""
    found = set()
    for block in _WHOLE_BLOCK.finditer(text):
        in_key = False
        for line in block[0].split("\n"):
            found.add(_key_text(line, in_key))
            in_key = in_key or bool(_key_text(line, False))
    rest = _WHOLE_BLOCK.sub("\n", text)
    first = _BEGIN.search(rest)
    if first:
        in_block, continued, in_key = True, False, False
        for line in rest[first.start():].split("\n")[1:]:
            in_block = bool(_BEGIN.search(line)) or (in_block and (continued or bool(_KEY_LINE.fullmatch(line))))
            continued = in_block and line.rstrip("\r").endswith("\\")      # a header that goes on in the next line
            found.add(_key_text(line, in_block and in_key))
            in_key = in_block and (in_key or bool(_key_text(line, False)))
    return frozenset(found - {""})


def key_start(line: str) -> str:
    """The BEGIN marker in a line, or ""."""
    m = _BEGIN.search(line)
    return m[0] if m else ""


def remove_strings(text: str, strings) -> str:
    for s in sorted(strings, key=len, reverse=True):
        text = re.sub(rf"(?<![A-Za-z0-9+/=]){re.escape(s)}(?![A-Za-z0-9+/=])", _KEY_GONE, text)
    return text


def has_secret(text: str) -> bool:
    return bool(scrub(text)[1])
