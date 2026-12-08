"""Allowlist sanitiser for the HTML that python-markdown produces from page text (stdlib only).

Guide pages come from project text, model answers and hand edits, so the converted HTML is not trusted.
Allowed: a fixed set of tags with a fixed set of attributes; links only to http, https, mailto, relative paths and #anchors; images only as relative paths.
A tag that is not allowed is not dropped: its text is escaped and stays visible (`<script>` shows as text, nothing runs).
Comments, declarations and processing instructions are removed. Attribute values are always re-quoted and escaped."""
import html
import re
from html.parser import HTMLParser

ALLOWED = {
    "p": (), "br": (), "hr": (), "h1": ("id",), "h2": ("id",), "h3": ("id",), "h4": ("id",), "h5": ("id",), "h6": ("id",),
    "ul": (), "ol": ("start",), "li": (), "blockquote": (), "pre": (), "code": ("class",), "em": (), "strong": (), "b": (), "i": (), "u": (),
    "s": (), "sub": (), "sup": (), "small": (), "kbd": (), "dl": (), "dt": (), "dd": (), "div": ("class", "id"), "span": ("class", "id"),
    "table": (), "thead": (), "tbody": (), "tfoot": (), "tr": (), "th": ("style", "align"), "td": ("style", "align"),
    "a": ("href", "title", "id"), "img": ("src", "alt", "title"), "details": (), "summary": (),
}
VOID = {"br", "hr", "img"}
SCHEMES = ("http", "https", "mailto")
_SCHEME = re.compile(r"^([A-Za-z][A-Za-z0-9+.-]*):")
_BLANK = re.compile("[" + chr(0) + "-" + chr(32) + "]+")        # control characters and spaces
_CLASS = re.compile(r"^[A-Za-z0-9_ -]+$")
_ID = re.compile(r"^[A-Za-z0-9_:.-]+$")
_STYLE = re.compile(r"^\s*text-align:\s*(left|right|center)\s*;?\s*$")
_ALIGN = {"left", "right", "center"}


def safe_url(value: str) -> bool:
    v = _BLANK.sub("", value or "")      # browsers ignore control characters and spaces inside a scheme
    if not v:
        return False
    m = _SCHEME.match(v)
    return m is None if not m else m.group(1).lower() in SCHEMES


def _attr_ok(tag, name, value):
    if value is None:
        return False
    if name == "href":
        return safe_url(html.unescape(value))           # an unsafe link loses its href; the text stays
    if name == "src":                                   # images: relative files only, so an opened guide never fetches anything
        v = _BLANK.sub("", html.unescape(value)).replace("\\", "/")     # browsers read a backslash as a slash
        return safe_url(v) and not _SCHEME.match(v) and not v.startswith("//")
    if name == "class":
        return bool(_CLASS.match(value))
    if name == "id":
        return bool(_ID.match(value))
    if name == "style":
        return bool(_STYLE.match(html.unescape(value)))
    if name == "align":
        return value.lower() in _ALIGN
    if name == "start":
        return value.isdigit()
    return True


class _Clean(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.out = []

    def handle_starttag(self, tag, attrs):
        if tag not in ALLOWED:
            self.out.append(html.escape(self.get_starttag_text() or f"<{tag}>", quote=False))
            return
        keep = [(n, v) for n, v in attrs if n in ALLOWED[tag] and _attr_ok(tag, n, v)]
        self.out.append("<" + tag + "".join(f' {n}="{html.escape(html.unescape(v), quote=True)}"' for n, v in keep) + (" />" if tag in VOID else ">"))

    def handle_startendtag(self, tag, attrs):
        if tag in ALLOWED and tag not in VOID:
            self.handle_starttag(tag, attrs)
            self.out.append(f"</{tag}>")
        else:
            self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag not in ALLOWED:
            self.out.append(html.escape(f"</{tag}>", quote=False))
        elif tag not in VOID:
            self.out.append(f"</{tag}>")

    def handle_data(self, data):
        self.out.append(html.escape(data, quote=False))

    def handle_entityref(self, name):
        self.out.append(f"&{name};")

    def handle_charref(self, name):
        self.out.append(f"&#{name};")

    def handle_comment(self, data):
        pass

    def handle_decl(self, decl):
        pass

    def handle_pi(self, data):
        pass

    def unknown_decl(self, data):
        pass


def sanitize(markup: str) -> str:
    p = _Clean()
    p.feed(markup)
    p.close()
    return "".join(p.out)
