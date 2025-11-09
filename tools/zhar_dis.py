from typing import Optional

from core.bytecode import Code


def dis(code: Code, indent: int = 0):
    pad = " " * indent
    print(
        f"{pad}Code {code.name} (consts={len(code.consts)}, names={len(code.names)}, n={len(code.instrs)})"
    )
    for i, ins in enumerate(code.instrs):
        print(f"{pad}  {i:04d}: {ins.op} {'' if ins.arg is None else ins.arg}")
    for i, c in enumerate(code.consts):
        if isinstance(c, Code):
            print(f"{pad}  const[{i}]: <Code {c.name}>")
            dis(c, indent + 4)
        else:
            print(f"{pad}  const[{i}]: {c!r}")
