import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/claude")
from ex_a import EX_A
from ex_b import EX_B

EXS = EX_A + EX_B
STUB = "/* write this file (see the task) */\n"
TEMPLATE = "#include <stdio.h>\n\nint main(void) {\n    /* write your program here */\n    return 0;\n}\n"

public, private = [], []
for i, e in enumerate(EXS, 1):
    sol = e["sol"]
    if isinstance(sol, str):
        starter = {"main.c": TEMPLATE}
        solution = {"main.c": sol}
    else:
        solution = dict(sol)
        starter = {}
        for name in solution:
            starter[name] = solution[name] if name == "main.c" else STUB
    first = e["tests"][0]
    opts = first[2] if len(first) > 2 else {}
    public.append({
        "id": i, "ch": e["ch"], "sub": e["sub"], "title": e["title"],
        "task": e["task"], "hint": e["hint"],
        "example": {"stdin": first[0], "expected": first[1],
                    "args": opts.get("args", []), "env": opts.get("env", {})},
        "starter": starter,
    })
    private.append({
        "id": i, "solution": solution,
        "tests": [{"stdin": t[0], "expected": t[1],
                   "args": (t[2] if len(t) > 2 else {}).get("args", []),
                   "env": (t[2] if len(t) > 2 else {}).get("env", {})} for t in e["tests"]],
    })

os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
with open(os.path.join(HERE, "data", "public.json"), "w", encoding="utf-8") as f:
    json.dump(public, f, ensure_ascii=False, indent=1)
with open(os.path.join(HERE, "data", "private.json"), "w", encoding="utf-8") as f:
    json.dump(private, f, ensure_ascii=False, indent=1)
print("exercises:", len(public))
