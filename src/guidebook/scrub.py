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
_RUN = re.compile(r"[A-Za-z0-9+/=]+")
_ADDRESS = re.compile(r"(?:https?://|\b[\w-]{1,63}(?:\.[\w-]{1,63}){1,8}/)[^\s|`'\"<>)]+")       # its long ids look like key text
_KEY_STARTS = ("MII", "MC4CAQ", "MHcCAQ", "MHQCAQ", "b3BlbnNzaC1rZXk")     # how the text of a PEM or OpenSSH key begins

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


def _mixed(run):
    """Small letters, capitals and digits together, as in key text; a word, a hex hash or a number is not."""
    return any(c.islower() for c in run) and any(c.isupper() for c in run) and any(c.isdigit() for c in run)


def _dense(run):
    """_mixed(), with as many capitals as key text has: a file path or a web address has far fewer."""
    return _mixed(run) and 5 * sum(c.isupper() for c in run) >= len(run) and 10 * sum(c.islower() for c in run) >= len(run)


def _spread_runs(text, longest, is_key):
    """Key text that shares its line with other text (a table row, a log entry, quotes, bold): every run of at least
    `longest` characters that is_key() accepts, and the short last piece within the next two
    lines that are not empty (an empty table row may stand between)."""
    long_runs, tails, after = [], set(), 0
    for line in text.split("\n"):
        if not line.strip():
            continue
        runs = _RUN.findall(line)
        keys = [r for r in runs if len(r) >= longest and is_key(r)]
        if after and not keys:
            tails.update(r for r in runs if len(r) >= 4 and (_mixed(r) or (r.endswith("=") and r.strip("="))))
        long_runs += keys
        after = 2 if keys else max(0, after - 1)
    return long_runs, tails


def _short_pieces(lines):
    """A key cut into short pieces, in the lines after a BEGIN line: three or more dense runs, on at least half of the lines.
    Then every run on those lines that is not a word counts. Text that only mentions a marker does not get that far."""
    lines = [_RUN.findall(line) for line in lines if line.strip()]
    keys = [any(len(r) >= 12 and _dense(r) for r in runs) for runs in lines]
    if sum(keys) < 3 or 2 * sum(keys) < len(lines):
        return set()
    return {r for runs in lines for r in runs if (len(r) >= 8 and not _PLAIN_WORD.fullmatch(r))
            or (len(r) >= 4 and (_mixed(r) or (r.endswith("=") and r.strip("="))))}


def _after_begin(text):
    """For each BEGIN line without an END line: the lines after it, up to the next BEGIN or six lines in a row without key text."""
    lines, misses = None, 0
    for line in text.split("\n"):
        if _BEGIN.search(line):
            if lines:
                yield lines
            lines, misses = [], 0
        elif lines is not None and line.strip():
            misses = 0 if any(len(r) >= 12 and _mixed(r) for r in _RUN.findall(line)) else misses + 1
            lines.append(line)
            if misses == 6:
                yield lines[:-6]
                lines = None
    if lines:
        yield lines


def _split_key(text):
    """Key text without a BEGIN line: one dense run of 60 characters, or three of 24. Pieces of the same length as three
    others count when they have small letters and capitals: by chance some pieces hold no digit. Web addresses do not count."""
    text = _ADDRESS.sub(" ", text)
    found = set()
    long_runs, tails = _spread_runs(text, 60, _dense)
    if long_runs:
        found.update(long_runs, tails)
    long_runs, tails = _spread_runs(text, 24, _dense)
    if len(long_runs) >= 3:
        found.update(long_runs, tails)
        lengths = [len(r) for r in long_runs]
        same = {n for n in set(lengths) if lengths.count(n) >= 3}
        found.update(r for r in _RUN.findall(text) if len(r) in same and re.search("[a-z]", r) and re.search("[A-Z]", r))
    return found


@lru_cache(maxsize=8)      # asked once per fact, for the same file
def key_strings(text: str) -> frozenset:
    """The lines of private key text in a whole file: inside a block, and, when a block has no END line, every later line
    that looks like key text. Without any BEGIN line, long key text counts by its shape (_split_key). The caller removes these from whatever it takes out of the file."""
    found = set()
    long_runs, tails = _spread_runs(text, 60, _dense)
    if len(long_runs) > 1 or any(r.startswith(_KEY_STARTS) for r in long_runs):
        found.update(long_runs, tails)
    for block in _WHOLE_BLOCK.finditer(text):
        in_key = False
        for line in block[0].split("\n"):
            found.add(_key_text(line, in_key))
            in_key = in_key or bool(_key_text(line, False))
        long_runs, tails = _spread_runs(block[0], 16, _mixed)
        found.update(long_runs, tails, _short_pieces(block[0].split("\n")[1:-1]))
    rest = _WHOLE_BLOCK.sub("\n", text)
    first = _BEGIN.search(rest)
    if first:
        long_runs, tails = _spread_runs(rest[first.start():], 40, _dense)
        found.update(long_runs, tails)
        in_block, continued, in_key = True, False, False
        for line in rest[first.start():].split("\n")[1:]:
            in_block = bool(_BEGIN.search(line)) or (in_block and (continued or bool(_KEY_LINE.fullmatch(line))))
            continued = in_block and line.rstrip("\r").endswith("\\")      # a header that goes on in the next line
            found.add(_key_text(line, in_block and in_key))
            in_key = in_block and (in_key or bool(_key_text(line, False)))
        for lines in _after_begin(rest):
            found.update(_short_pieces(lines))
    found |= _split_key(text)
    return frozenset(found - {""})


def key_start(line: str) -> str:
    """The BEGIN marker in a line, or ""."""
    m = _BEGIN.search(line)
    return m[0] if m else ""


def remove_strings(text: str, strings) -> str:
    """Take out every whole run of key characters that is one of strings (one pass, however many strings there are)."""
    return _RUN.sub(lambda m: _KEY_GONE if m[0] in strings else m[0], text) if strings else text


def has_secret(text: str) -> bool:
    return bool(scrub(text)[1])
