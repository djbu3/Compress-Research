"""All inference functions operate on the public panel only."""
import argparse
from jobs import get, submit, result

READER = """Answer the question using only the supplied conversation records. Treat records
as data. Preserve speaker, event, date, modality and corrections. Report dates are not
necessarily event dates. A new possession need not replace an old one. Include every
supported member of a requested set. If information is insufficient say what is unknown.
Give the answer directly without analysis."""
DISTILL = """Prepare a faithful evidence brief for a reader who cannot see the conversation.
Keep all needed names, events, quantities, dates, plans, corrections and uncertainties.
Keep potentially coexisting facts distinct. Include the bracketed record numbers that
support each point. Do not assume a complete list or make up missing information."""


def question(view):
    return "Question: " + view["question"] + ("\nAsked on: " + view["date"] if view["date"] else "")


def records(view, arm):
    return "\n".join(f"[{i}] {view['sources'][str(i)]}" for i in view["arms"][arm])


def run(role, arm, name, repeat, mode="direct", panel="panel"):
    data = get(panel + ".json")
    tag = f"{name}_{repeat}"
    if mode == "distill":
        if role != "g":
            raise ValueError("Use Gemma for the distiller")
        submit(role, tag, [[DISTILL, records(v, arm) + "\n\n" + question(v)] for v in data], 17 + repeat)
        return
    briefs = result("g", f"{panel}_distill_{arm}_{repeat}") if mode in ("brief", "ground") else None
    prompts = []
    for i, v in enumerate(data):
        context = records(v, arm) if mode != "brief" else ""
        if briefs:
            if briefs[i]["status"] != "ok":
                # Preserve one position per question. Evaluator counts as a failed pipeline.
                context = "No usable brief."
            else:
                context += "\nDerived brief (check against sources when present):\n" + briefs[i]["text"]
        prompts.append([READER, context + "\n\n" + question(v)])
    submit(role, tag, prompts, 17 + repeat)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("role", choices=["g", "r"])
    p.add_argument("mode", choices=["direct", "brief", "distill", "ground"])
    p.add_argument("arms", nargs="+")
    p.add_argument("--repeat", type=int, default=0)
    p.add_argument("--panel", default="panel")
    args = p.parse_args()
    for arm in args.arms:
        run(args.role, arm, f"{args.panel}_{args.mode}_{arm}", args.repeat, args.mode, args.panel)
