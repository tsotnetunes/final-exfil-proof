"""Copies the sealed days from finalexfil.com/proof, and our words about posts on X, into this repository.

Every day is checked before it is kept: the fingerprint has to be the SHA-256 of the sealed line, the line has to name
its day, its count and the fingerprint of the day before, and the list of the evening has to lead to the root in the line
(check.py). A line and a list that are already here never change: when the site shows another line for the same day, or
lacks a day that is here, this stops with an error and commits nothing. Only a witness's answer may still grow, because
the Bitcoin block comes some hours later.

posts.json holds what finalexfil.com/posts says about each post, in our own words. It may change and grow, and its
history here shows how. When it cannot be read, the days are copied all the same.

The commit is made through GitHub's own interface, without a name of ours, so GitHub signs and dates it.
Python's standard library only. `python3 copy.py --dry` checks and shows what it would do.
"""

import base64
import csv
import hashlib
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

from check import problems

SITE = "https://finalexfil.com/proof"
POSTS = "https://finalexfil.com/posts/all.json"
FILES = ("line.json", "list.json", "bitcoin.ots", "digicert.tsr", "freetsa.tsr")
AGENT = "final-exfil-proof copy (https://github.com/tsotnetunes/final-exfil-proof)"


def get(url: str) -> bytes:
    """One read, tried three times: a deploy of the site can take a minute."""
    for turn in range(3):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": AGENT})
            with urllib.request.urlopen(request, timeout=30) as answer:
                return answer.read()
        except (urllib.error.URLError, TimeoutError) as error:
            if turn == 2:
                raise SystemExit(f"{url}: {error}")
            time.sleep(20)
    raise AssertionError


def here(path: str) -> bytes | None:
    try:
        with open(path, "rb") as file:
            return file.read()
    except FileNotFoundError:
        return None


def check(days: list[dict]) -> None:
    """Every fingerprint again, and the chain from the first day on."""
    before = None
    for d in days:
        day, line = d["day"], d["line"]
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
            raise SystemExit("a day has no date")
        if hashlib.sha256(line.encode()).hexdigest() != d["seal"]:
            raise SystemExit(f"{day}: the fingerprint does not belong to the line")
        says = json.loads(line)
        if (says["day"], says["rumors"], says["prev"]) != (day, d["rumors"], before):
            raise SystemExit(f"{day}: the line does not fit its day, its count or the day before")
        kept = here(f"days/{day}/line.json")
        if kept is not None and kept != line.encode():
            raise SystemExit(f"{day}: the site shows another line than the one kept here")
        before = d["seal"]
    site = {d["day"] for d in days}
    gone = [day for day in sorted(os.listdir("days") if os.path.isdir("days") else []) if day not in site]
    if gone:
        raise SystemExit(f"the site no longer shows {', '.join(gone)}")


def new_files(days: list[dict]) -> dict[str, bytes]:
    out: dict[str, bytes] = {}
    for d in days:
        for name in FILES:
            if name not in d["files"]:
                continue
            path = f"days/{d['day']}/{name}"
            kept = here(path)
            # the way into the Bitcoin chain is complete once the site names the block: read it once more then
            done = kept is not None and not (name == "bitcoin.ots" and d["bitcoin"]["block"] and is_open(kept))
            if done:
                continue
            body = d["line"].encode() if name == "line.json" else get(f"{SITE}/{d['day']}/{name}")
            if name == "list.json" and (wrong := problems(body.decode(), d["line"])):
                raise SystemExit(f"{d['day']}: {'; '.join(wrong)}")
            if body != kept:
                out[path] = body
    table = io.StringIO()
    rows = csv.writer(table, lineterminator="\n")
    rows.writerow(["day", "open_rumors", "fingerprint", "bitcoin_block"])
    for d in days:
        rows.writerow([d["day"], d["rumors"], d["seal"], (d["bitcoin"] or {}).get("block") or ""])
    if table.getvalue().encode() != here("days.csv"):
        out["days.csv"] = table.getvalue().encode()
    return out


# the mark of an answer that still waits for its block, and of one that has it (OpenTimestamps' file format)
WAITS, HAS_BLOCK = bytes.fromhex("83dfe30d2ef90c8e"), bytes.fromhex("0588960d73d71901")


def is_open(ots: bytes) -> bool:
    return HAS_BLOCK not in ots and WAITS in ots


def posts() -> bytes | None:
    """What the site says about posts on X, when it is a whole answer and says something new. A list that has lost most of
    its posts is not taken over: that is a fault of the site, not a change."""
    try:
        body = get(POSTS)
        listed = json.loads(body)["posts"]
        if not all(re.fullmatch(r"https://x\.com/i/status/\d{15,20}", p["link"]) and p["title"] for p in listed):
            raise ValueError("a post without a link or a title")
        kept = here("posts.json")
        if kept is not None and len(listed) < len(json.loads(kept)["posts"]) * 0.8:
            raise ValueError(f"only {len(listed)} posts are left")
        return None if body == kept else body
    except (SystemExit, ValueError, KeyError, TypeError) as error:
        print(f"the posts were left out: {error}")
        return None


def message(new: dict[str, bytes], days: list[dict]) -> str:
    by_day = {d["day"]: d for d in days}
    lines = []
    for day in sorted({p.split("/")[1] for p in new if p.startswith("days/")}):
        d = by_day[day]
        if f"days/{day}/line.json" in new:
            lines.append(f"{day}: {d['rumors']} open rumors, {d['seal']}")
        elif d["bitcoin"] and d["bitcoin"]["block"]:
            lines.append(f"{day}: in the Bitcoin chain, block {d['bitcoin']['block']}")
        elif f"days/{day}/list.json" in new:
            lines.append(f"{day}: the list with all {d['rumors']} numbers")
        else:
            lines.append(f"{day}: more answers of the witnesses")
    if "posts.json" in new:
        lines.append(f"posts on X: what we say about {len(json.loads(new['posts.json'])['posts'])} of them")
    if not lines:
        return "The list of days"
    return lines[0] if len(lines) == 1 else f"{len(lines)} news\n\n" + "\n".join(lines)


def commit(new: dict[str, bytes], text: str) -> str:
    repo, token = os.environ["GITHUB_REPOSITORY"], os.environ["GH_TOKEN"]

    def api(method: str, path: str, body: dict | None = None) -> dict:
        request = urllib.request.Request(
            f"https://api.github.com/repos/{repo}/{path}",
            method=method,
            data=json.dumps(body).encode() if body else None,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": AGENT,
            },
        )
        with urllib.request.urlopen(request, timeout=30) as answer:
            return json.load(answer)

    head = api("GET", "git/ref/heads/main")["object"]["sha"]
    base = api("GET", f"git/commits/{head}")["tree"]["sha"]
    tree = []
    for path, body in sorted(new.items()):
        blob = api("POST", "git/blobs", {"content": base64.b64encode(body).decode(), "encoding": "base64"})
        tree.append({"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]})
    made = api("POST", "git/trees", {"base_tree": base, "tree": tree})["sha"]
    # no author and no committer are given: then GitHub signs the commit itself
    done = api("POST", "git/commits", {"message": text, "tree": made, "parents": [head]})["sha"]
    api("PATCH", "git/refs/heads/main", {"sha": done, "force": False})
    return done


def main() -> None:
    days = sorted(json.loads(get(f"{SITE}/days.json"))["days"], key=lambda d: d["day"])
    if not days:
        raise SystemExit("the site shows no day")
    check(days)
    new = new_files(days)
    if (words := posts()) is not None:
        new["posts.json"] = words
    if not new:
        print(f"{len(days)} days, all here and unchanged")
        return
    text = message(new, days)
    print(text)
    for path, body in sorted(new.items()):
        print(f"  {path}, {len(body)} bytes")
    if "--dry" not in sys.argv:
        print("committed", commit(new, text))


if __name__ == "__main__":
    main()
