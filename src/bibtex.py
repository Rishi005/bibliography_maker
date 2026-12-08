from entry_types import fields_for


def references_for_download(references, selected_ids=None):
    if selected_ids is None:
        return references

    selected_ids = set(selected_ids)
    return [
        reference for reference in references
        if str(reference.id) in selected_ids
    ]


def to_bibtex(reference):
    lines = ["@"+reference.entry_type + "{" + reference.citekey+","]
    for field in fields_for(reference.entry_type):
        value = getattr(reference, field.name)
        if field.name != "citekey" and value:
            lines.append(f"  {field.name} = {{{value}}},")
    lines.append("}")
    return "\n".join(lines)
