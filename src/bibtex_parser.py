import re
import unicodedata
from typing import TYPE_CHECKING, TypedDict

if TYPE_CHECKING:
    from entities.source import Source


class BibTeXEntry(TypedDict):
    entry_type: str
    citation_key: str
    fields: dict[str, str]


def bibtex_entry_to_tuples(entry: BibTeXEntry) -> list[tuple[str, str]]:
    return [
        ("Type", entry["entry_type"]),
        ("Citation key", entry["citation_key"]),
        *entry["fields"].items(),
    ]


def _split_top_level(text: str, separator: str) -> list[str]:
    parts = []
    start = 0
    brace_depth = 0
    in_quotes = False
    escaped = False

    for index, character in enumerate(text):
        if escaped:
            escaped = False
        elif character == "\\":
            escaped = True
        elif character == '"' and brace_depth == 0:
            in_quotes = not in_quotes
        elif not in_quotes:
            if character == "{":
                brace_depth += 1
            elif character == "}":
                brace_depth -= 1
            elif character == separator and brace_depth == 0:
                parts.append(text[start:index])
                start = index + 1

    parts.append(text[start:])
    return parts


def _entry_body_end(data: str, start: int, opening: str) -> int:
    closing = "}" if opening == "{" else ")"
    depth = 1
    brace_depth = 0
    in_quotes = False
    escaped = False

    for index in range(start, len(data)):
        character = data[index]
        if escaped:
            escaped = False
        elif character == "\\":
            escaped = True
        elif character == '"' and brace_depth == 0:
            in_quotes = not in_quotes
        elif not in_quotes:
            if character == "{":
                brace_depth += 1
            elif character == "}":
                if brace_depth > 0:
                    brace_depth -= 1
                elif closing == "}":
                    depth -= 1
                    if depth == 0:
                        return index
            elif brace_depth == 0 and character == opening:
                depth += 1
            elif brace_depth == 0 and character == closing:
                depth -= 1
                if depth == 0:
                    return index

    raise ValueError("Unterminated BibTeX entry")


def _clean_value(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and (
        (value.startswith("{") and value.endswith("}"))
        or (value.startswith('"') and value.endswith('"'))
    ):
        return value[1:-1].strip()
    return value


def parse_bibtex_data(data: str) -> list[BibTeXEntry]:
    entries = []
    position = 0

    while (entry_start := data.find("@", position)) != -1:
        type_start = entry_start + 1
        opening_index = type_start
        while opening_index < len(data) and data[opening_index] not in "{(":
            opening_index += 1

        if opening_index == len(data):
            raise ValueError("BibTeX entry is missing an opening brace or parenthesis")

        entry_type = data[type_start:opening_index].strip().lower()
        closing_index = _entry_body_end(data, opening_index + 1, data[opening_index])
        body = data[opening_index + 1 : closing_index]
        position = closing_index + 1

        parts = _split_top_level(body, ",")
        if not parts[0].strip():
            raise ValueError("BibTeX entry is missing a citation key")

        fields = {}
        for field in parts[1:]:
            assignment = _split_top_level(field, "=")
            if len(assignment) < 2:
                continue
            name, value = assignment[0].strip().lower(), "=".join(assignment[1:])
            if name:
                fields[name] = _clean_value(value)

        entries.append(
            {
                "entry_type": entry_type,
                "citation_key": parts[0].strip(),
                "fields": fields,
            }
        )

    return entries


_INVALID_KEY_CHARS_RE = re.compile(r"[\s,{}=\"']+")
_NON_ALNUM_RE = re.compile(r"[^a-z0-9]")
_WHITESPACE_RE = re.compile(r"\s+")
_INVALID_FIELD_CHARS_RE = re.compile(r"[^a-z0-9_-]")
_AND_SPLIT_RE = re.compile(r"\s+and\s+", re.IGNORECASE)
_NEWLINES_RE = re.compile(r"[\r\n]+")


def _sanitize_entry_type(raw_type: str | None) -> str:
    if not raw_type:
        return "misc"
    sanitized = _NON_ALNUM_RE.sub("", raw_type.lower())
    return sanitized or "misc"


def _sanitize_citation_key(raw_key: str) -> str:
    return _INVALID_KEY_CHARS_RE.sub("", raw_key)


def _normalize_ascii_alnum(text: str) -> str:
    ascii_text = (
        unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    )
    return _NON_ALNUM_RE.sub("", ascii_text.lower())


def _extract_first_author_surname(author: str) -> str:
    first_author = _AND_SPLIT_RE.split(author.strip())[0].strip()
    if not first_author:
        return ""
    if "," in first_author:
        surname_part = first_author.split(",", 1)[0].strip()
    else:
        tokens = first_author.split()
        surname_part = tokens[-1] if tokens else ""
    return _normalize_ascii_alnum(surname_part)


def _generate_citation_key(
    source_id: int,
    raw_key: str | None,
    author: str | None,
    year: str | None,
) -> str:
    if raw_key:
        sanitized = _sanitize_citation_key(raw_key)
        if sanitized:
            return sanitized

    surname = _extract_first_author_surname(author) if author else ""
    if not surname:
        return f"source{source_id}"

    year_digits = "".join(ch for ch in (year or "") if ch.isdigit())
    return f"{surname}{year_digits}"


def _deduplicate_key(base_key: str, used_keys: set[str]) -> str:
    candidate = base_key
    suffix = 2
    while candidate.lower() in used_keys:
        candidate = f"{base_key}_{suffix}"
        suffix += 1
    used_keys.add(candidate.lower())
    return candidate


def _normalize_field_name(raw_name: str) -> str:
    collapsed = _WHITESPACE_RE.sub("_", raw_name.strip().lower())
    return _INVALID_FIELD_CHARS_RE.sub("", collapsed)


def _escape_unbalanced_braces(text: str) -> str:
    open_stack: list[int] = []
    escape_indices: set[int] = set()
    escaped = False

    for index, ch in enumerate(text):
        if escaped:
            escaped = False
        elif ch == "\\":
            escaped = True
        elif ch == "{":
            open_stack.append(index)
        elif ch == "}":
            if open_stack:
                open_stack.pop()
            else:
                escape_indices.add(index)

    escape_indices.update(open_stack)
    if not escape_indices and not escaped:
        return text

    parts = [f"\\{ch}" if i in escape_indices else ch for i, ch in enumerate(text)]
    if escaped:
        parts.append("\\")
    return "".join(parts)


def _format_field_value(value: str) -> str:
    single_line = _NEWLINES_RE.sub(" ", value).strip()
    return _escape_unbalanced_braces(single_line)


def _serialize_source(source: "Source", used_keys: set[str]) -> str:
    raw_type: str | None = None
    raw_key: str | None = None
    body_fields: dict[str, str] = {}

    for raw_name, raw_value in source.fields:
        value = raw_value.strip()
        lowered_name = raw_name.strip().lower()
        if lowered_name == "type":
            if value:
                raw_type = value
            continue
        if lowered_name == "citation key":
            if value:
                raw_key = value
            continue
        if not value:
            continue

        norm_name = _normalize_field_name(raw_name)
        if not norm_name:
            continue
        body_fields[norm_name] = _format_field_value(value)

    entry_type = _sanitize_entry_type(raw_type)
    base_key = _generate_citation_key(
        source.id,
        raw_key,
        body_fields.get("author"),
        body_fields.get("year"),
    )
    citation_key = _deduplicate_key(base_key, used_keys)

    lines = [f"@{entry_type}{{{citation_key},"]
    field_items = list(body_fields.items())
    for index, (field_name, field_value) in enumerate(field_items):
        comma = "," if index < len(field_items) - 1 else ""
        lines.append(f"  {field_name} = {{{field_value}}}{comma}")
    lines.append("}")
    return "\n".join(lines)


def sources_to_bibtex(sources: list["Source"]) -> str:
    """Serialize Source objects into a BibTeX string."""
    if not sources:
        return ""
    used_keys: set[str] = set()
    return (
        "\n\n".join(_serialize_source(source, used_keys) for source in sources) + "\n"
    )
