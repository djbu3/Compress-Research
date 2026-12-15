"""Validate source membership and render the structured brief without a second ID list."""
import re


def citations(text, normalize=False):
    cited = set()
    for group in re.findall(r"\[([^\[\]\n]+)\]", text):
        for part in re.split(r"[,;]" if normalize else ",", group):
            marker = part.strip()
            if normalize:
                marker = re.sub(r"^source ids?:\s*(?=\S+::turn:)", "", marker, flags=re.I)
            if marker:
                cited.add(marker)
    return cited


def structured_brief(payload, sources):
    if not isinstance(payload, dict) or set(payload) != {"task","direct","related","conflicts","missing"}:
        raise ValueError("Invalid brief schema")
    if payload["task"] not in ("recall", "advice", "calculation", "history", "other"):
        raise ValueError("Invalid task")
    missing = payload["missing"]
    if not isinstance(missing, list) or any(not isinstance(x, str) or not x.strip()
                                           or "::turn:" in x for x in missing):
        raise ValueError("Invalid missing information")
    used = {}
    lines = ["Task (model interpretation): " + payload["task"]]
    for key, title in (("direct","Direct support"), ("related","Related evidence only"),
                       ("conflicts","Competing reports")):
        records = payload[key]
        if not isinstance(records, list):
            raise ValueError("Invalid record list")
        lines.append(title + ":")
        for row in records:
            if not isinstance(row, dict) or set(row) != {"claim","source_ids"}:
                raise ValueError("Invalid brief record")
            ids, claim = row["source_ids"], row["claim"]
            if (not isinstance(claim, str) or not claim.strip() or "::turn:" in claim
                    or not isinstance(ids, list) or not ids
                    or any(not isinstance(i, str) or i not in sources for i in ids)):
                raise ValueError("Missing or unsupported brief citation")
            used.update(dict.fromkeys(ids))
            lines.append("- " + " ".join(claim.split()) + " " +
                         " ".join(f"[{i}]" for i in dict.fromkeys(ids)))
        if not records:
            lines.append("(none identified)")
    if not used and not missing:
        raise ValueError("Empty brief")
    return {"brief": "\n".join(lines), "source_ids": list(used),
            "uncertainties": missing, "structured": payload}
