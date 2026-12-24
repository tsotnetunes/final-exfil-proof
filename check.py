"""Works the fingerprint of an evening out again, from every number in its list.

    python3 check.py list.json line.json

It needs nothing but Python and asks nobody. First each line of the list becomes a leaf, the leaves become one root
(the tree of RFC 6962), and the root has to be the one in line.json. Then the fingerprint is the SHA-256 of line.json:
the number that DigiCert, FreeTSA and the Bitcoin chain have seen.
"""

import hashlib
import json
import sys


def sha(*parts: bytes) -> bytes:
    return hashlib.sha256(b"".join(parts)).digest()


def root(leaves: list[bytes]) -> bytes:
    """The one value that stands for all leaves."""
    if len(leaves) == 1:
        return leaves[0]
    cut = 1
    while cut * 2 < len(leaves):
        cut *= 2
    return sha(b"\x01", root(leaves[:cut]), root(leaves[cut:]))


def list_root(lines: list[dict]) -> str:
    lines = sorted(lines, key=lambda x: x["slot"])
    return root([sha(b"\x00", bytes.fromhex(x["salt"]), x["line"].encode()) for x in lines]).hex()


def problems(list_text: str, line_text: str) -> list[str]:
    """What does not fit between a list and its sealed line; an empty answer means that all of it does."""
    lines, says = json.loads(list_text)["lines"], json.loads(line_text)
    out = []
    if list_root(lines) != says["root"]:
        out.append("the list does not lead to the root in line.json")
    if len(lines) != says["rumors"] + 1:
        out.append(f"the list has {len(lines) - 1} rumors, line.json says {says['rumors']}")
    if any(json.loads(x["line"])["day"] != says["day"] for x in lines):
        out.append("a line of the list belongs to another day")
    return out


def words(said: dict) -> list[str]:
    """A line of the list, the way somebody reads it."""
    if "claim" in said:
        return [f"{said['p']:>3}%  {said['claim']}"]
    out = [f"{said['average']:>3}%  (so many of the earlier rumors came true)"]
    if "stock" in said:  # since 24 Dec 2026, on trading days: seven levels for each of the next 63 trading days
        low, high = (said["stock"]["levels"].index(level) for level in (10, 90))
        for n in (1, 5, 21, 63):
            move = said["stock"]["moves"][n - 1]
            out.append(f"      the stock after {n:>2} trading day{'s' if n > 1 else ''}: {move[low]:+.1f}% to {move[high]:+.1f}%, 80 of 100 times")
    if "test" in said:  # the SHA-256 of a file in tests/
        out.append(f"      the test on {said['test']['rumors']} old rumors: {said['test']['sha256']}")
    return out


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as a, open(sys.argv[2], encoding="utf-8", newline="") as b:
        list_text, line_text = a.read(), b.read()
    wrong = problems(list_text, line_text)
    for w in wrong:
        print("WRONG:", w)
    says = json.loads(line_text)
    print(f"{says['day']}, {says['rumors']} rumors")
    for x in sorted(json.loads(list_text)["lines"], key=lambda x: x["slot"]):
        for text in words(json.loads(x["line"])):
            print(" ", text)
    print("fingerprint", hashlib.sha256(line_text.encode()).hexdigest())
    print("The list is the one that was locked." if not wrong else "This is not the list that was locked.")
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    main()
