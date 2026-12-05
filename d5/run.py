import sys
from typing import Tuple


def operate(cur: int, op: str) -> int:
    if op.isdigit():
        return cur * 10 + int(op)
    if op.startswith("*"):
        return cur * int(op[1:])
    if op.startswith("/"):
        return cur // int(op[1:])
    if op == "bksp":
        return cur // 10
    if op == "oct":
        return int(oct(cur)[2:])
    idx = op.find("->")
    if idx == -1:
        raise ValueError("unrecognized operator")
    a, b = op[:idx], op[idx + 2 :]
    return int(str(cur).replace(a, b))


def backtrack(val: int, ops: Tuple[str], count: int):
    if count > 3:
        return

    vals1.add(val)
    for op in ops:
        backtrack(operate(val, op), ops, count + 1)


def backtrack2(val: int, ops: Tuple[str]):
    if val in vals2:
        return
    vals2.add(val)
    for op in ops:
        v = operate(val, op)
        if v > 9999:
            continue
        backtrack2(v, ops)


if __name__ == "__main__":
    filename = sys.argv[1]
    counts = {}
    with open(filename, "r") as f:
        ops = tuple(s[1:-1] for s in f.read().strip().split(" "))

    vals1 = {0}
    backtrack(0, ops, 0)

    vals2 = {0}
    stack = [0]
    while stack:
        cur = stack.pop()
        for op in ops:
            v = operate(cur, op)
            if v > 9999 or v in vals2:
                continue
            vals2.add(v)
            stack.append(v)

    print(sum(vals1), sum(vals2))
