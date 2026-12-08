"""Reject active content and ambiguous markup in contributed chapter fragments."""

from html import unescape
from html.entities import html5
from html.parser import HTMLParser
import re
import unicodedata
from urllib.parse import unquote, urlsplit


INLINE = {"a", "br", "code", "em", "strong", "sub", "sup", "var"}
BLOCK = {"h1", "h2", "ol", "p", "pre", "section", "table", "ul"}
ATTRIBUTES = {
    "a": {"href", "class"},
    "p": {"class", "aria-label"},
    "h1": {"id"},
    "h2": {"id"},
    "section": {"aria-labelledby"},
    "th": {"scope"},
}
CLASSES = {"a": {"source-ref"}, "p": {"eyebrow", "chapter-lead", "math-block"}}
CHILDREN = {
    "table": {"caption", "thead", "tbody"},
    "thead": {"tr"},
    "tbody": {"tr"},
    "tr": {"td", "th"},
    "ol": {"li"},
    "ul": {"li"},
}
TAGS = INLINE | BLOCK | {"caption", "thead", "tbody", "tr", "td", "th", "li"}
IDENTIFIER = re.compile(r"[a-z][a-z0-9-]{0,79}\Z")
SOURCE_LINK = re.compile(r"\.\./source/[A-Za-z0-9]+\.html#L[1-9][0-9]*\Z")
START_TAG = re.compile(
    r"<[A-Za-z][A-Za-z0-9]*(?:\s+[A-Za-z][A-Za-z0-9:-]*\s*=\s*"
    r"(?:\"[^\"<>]*\"|'[^'<>]*'))*\s*/?>\Z"
)
END_TAG = re.compile(r"</[A-Za-z][A-Za-z0-9]*\s*>\Z")


def _reject(reason):
    raise ValueError("Unsafe or malformed prose HTML: " + reason)


def _safe_url(value):
    if any(c.isspace() or unicodedata.category(c) in {"Cc", "Cf"} for c in value):
        _reject("whitespace or control character in link")
    if SOURCE_LINK.fullmatch(value) or (value.startswith("#") and IDENTIFIER.fullmatch(value[1:])):
        return
    if not value.lower().startswith("https://"):
        _reject("link must be HTTPS, a source-line link or a local heading")
    if re.search(r"%(?![0-9A-Fa-f]{2})", value):
        _reject("invalid URL escape")
    decoded = value
    for _ in range(4):
        if "\\" in decoded or any(unicodedata.category(c) in {"Cc", "Cf"} for c in decoded):
            _reject("encoded control character or backslash in link")
        newer = unquote(decoded, errors="strict")
        if newer == decoded:
            break
        decoded = newer
    else:
        _reject("excessive nested URL escaping")
    try:
        parts = urlsplit(value)
        if parts.scheme != "https" or not parts.hostname or parts.username is not None or parts.password is not None:
            _reject("invalid HTTPS link or embedded credentials")
        parts.port
    except (ValueError, UnicodeError):
        _reject("invalid HTTPS URL")


class _ProseParser(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.source = source
        self.line_starts = [0] + [m.end() for m in re.finditer("\n", source)]
        self.stack = []
        self.ids = set()
        self.label_ids = set()

    def handle_starttag(self, tag, attrs):
        if tag not in TAGS:
            _reject("tag is not allowed: " + tag)
        if not START_TAG.fullmatch(self.get_starttag_text()):
            _reject("attributes must be quoted and separated by whitespace")
        parent = self.stack[-1] if self.stack else None
        allowed = CHILDREN.get(parent)
        if allowed is None:
            allowed = INLINE if parent in INLINE | {"h1", "h2", "p", "pre"} else INLINE | BLOCK
        if tag not in allowed:
            _reject("invalid nesting for " + tag)
        if tag == "a" and "a" in self.stack:
            _reject("nested links")
        seen = set()
        for name, value in attrs:
            if name in seen:
                _reject("duplicate attribute: " + name)
            seen.add(name)
            if name not in ATTRIBUTES.get(tag, set()) or value is None:
                _reject("attribute is not allowed: " + name)
            if name == "href":
                _safe_url(value)
            elif name == "class":
                classes = value.split()
                if not classes or not set(classes) <= CLASSES.get(tag, set()):
                    _reject("unknown prose class")
            elif name == "id":
                if not IDENTIFIER.fullmatch(value) or value == "main-content" or value in self.ids:
                    _reject("invalid, reserved or duplicate heading id")
                self.ids.add(value)
            elif name == "aria-labelledby":
                labels = value.split()
                if not labels or any(not IDENTIFIER.fullmatch(label) for label in labels):
                    _reject("invalid heading reference")
                self.label_ids.update(labels)
            elif name == "scope" and value not in {"row", "col"}:
                _reject("invalid table heading scope")
        if tag == "a" and "href" not in seen:
            _reject("a link needs an href")
        if tag != "br":
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        if tag != "br":
            _reject("only br may be self-closing")
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        line, column = self.getpos()
        offset = self.line_starts[line - 1] + column
        end = self.source.find(">", offset)
        if end < 0 or not END_TAG.fullmatch(self.source[offset:end + 1]):
            _reject("malformed closing tag")
        if not self.stack or self.stack[-1] != tag:
            _reject("unmatched closing tag: " + tag)
        self.stack.pop()

    def _text(self, data, reference=False):
        if any(unicodedata.category(c) == "Cc" and c not in "\t\r\n" for c in data):
            _reject("control character in text")
        if not reference and "<" in data:
            _reject("unescaped or incomplete markup")
        if self.stack and self.stack[-1] in CHILDREN and data.strip():
            _reject("text outside a list item or table cell")

    def handle_data(self, data):
        self._text(data)

    def handle_entityref(self, name):
        if name + ";" not in html5:
            _reject("unknown character reference")
        self._text(html5[name + ";"], reference=True)

    def handle_charref(self, name):
        try:
            codepoint = int(name[1:], 16) if name.lower().startswith("x") else int(name)
            if not 0 < codepoint <= 0x10FFFF or 0xD800 <= codepoint <= 0xDFFF:
                _reject("invalid numeric character reference")
            self._text(unescape("&#" + name + ";"), reference=True)
        except ValueError:
            _reject("invalid numeric character reference")

    def handle_comment(self, data):
        _reject("HTML comments are not chapter prose")

    def handle_decl(self, decl):
        _reject("document declarations are not allowed")

    def unknown_decl(self, data):
        _reject("unknown declaration")

    def handle_pi(self, data):
        _reject("processing instructions are not allowed")


def validate_fragment(fragment):
    """Validate without rewriting source bytes, preserving chapter review hashes."""
    if not isinstance(fragment, str):
        _reject("fragment must be UTF-8 text")
    parser = _ProseParser(fragment)
    parser.feed(fragment)
    parser.close()
    if parser.stack:
        _reject("unclosed tag: " + parser.stack[-1])
    if parser.label_ids - parser.ids:
        _reject("section references a missing heading")
