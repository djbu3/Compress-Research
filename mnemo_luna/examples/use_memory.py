"""Run from the mnemo_luna folder after installation. Uses the existing private key."""
import json

from mnemo_luna import Memory

with open("configs/openrouter.json", encoding="utf-8") as stream:
    config = json.load(stream)

with Memory.from_config(config) as memory:
    memory.add(
        messages=[
            {"role": "user", "speaker": "Joo", "dia_id": "d1",
             "content": "I moved to Seoul in May 2024."},
            {"role": "user", "speaker": "Joo", "dia_id": "d2",
             "content": "I am considering moving to Busan next year."},
        ],
        user_id="example-user",
        session_date="2026-12-15",
        session_id="location-example",
    )
    # Exactly one reader generation after retrieval; no query-time distiller.
    result = memory.answer("Where does Joo live?", user_id="example-user", distill=False)
    print(result["answer"])
    print(json.dumps(result["receipts"], ensure_ascii=False, indent=2))
    # Optional separate mode: memory.answer(..., distill=True) uses Luna then GPT-4o mini.
