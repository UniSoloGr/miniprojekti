from typing import TypedDict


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
