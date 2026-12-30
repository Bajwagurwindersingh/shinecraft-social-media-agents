#!/usr/bin/env python3
"""Approval queue tool for Shine Craft social media posts.

The queue is four folders under queue/:
  pending/   - waiting for Gurwinder's approval. NOTHING here can post.
  approved/  - Gurwinder said yes. The poster may take these.
  posted/    - posted and verified live. Links saved in post.json.
  rejected/  - Gurwinder said no. These never post.

Each post is a folder (a "package") named by its post id, containing:
  post.json  - channels, caption, scheduled time, video file name
  the video file itself

Commands:
  python3 scripts/queue.py list            show pending posts
  python3 scripts/queue.py list approved  show posts in any one folder
  python3 scripts/queue.py approve <id>   move pending -> approved
  python3 scripts/queue.py reject <id>    move pending -> rejected
  python3 scripts/queue.py unapprove <id> move approved -> pending (a WAIT)
  python3 scripts/queue.py status         counts for every folder

Only Python standard library. No keys, no network. Safe to run any time.
"""

import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
QUEUE = REPO / "queue"
STATES = ["pending", "approved", "posted", "rejected"]


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def load_post(folder: Path) -> dict:
    meta_file = folder / "post.json"
    if not meta_file.exists():
        return {}
    try:
        return json.loads(meta_file.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def save_post(folder: Path, meta: dict) -> None:
    (folder / "post.json").write_text(
        json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def find_package(post_id: str):
    """Return (state, folder) for a post id, or (None, None)."""
    for state in STATES:
        folder = QUEUE / state / post_id
        if folder.is_dir():
            return state, folder
    return None, None


def iter_packages(state: str):
    base = QUEUE / state
    if not base.is_dir():
        return
    for folder in sorted(base.iterdir()):
        if folder.is_dir():
            yield folder


def cmd_list(state: str) -> int:
    if state not in STATES:
        print(f"Unknown folder '{state}'. Use one of: {', '.join(STATES)}")
        return 2
    rows = list(iter_packages(state))
    print(f"{state}: {len(rows)} post(s)")
    for folder in rows:
        meta = load_post(folder)
        when = meta.get("scheduled_time", "?")
        video = meta.get("video_file", "?")
        caption = (meta.get("caption", "") or "").replace("\n", " ")
        if len(caption) > 60:
            caption = caption[:57] + "..."
        print(f"  - {folder.name} | posts at {when} | video: {video}")
        if caption:
            print(f"      caption: {caption}")
    return 0


def move(post_id: str, from_state: str, to_state: str, stamp_key: str) -> int:
    state, folder = find_package(post_id)
    if folder is None:
        print(f"No post with id '{post_id}' in the queue.")
        return 1
    if state != from_state:
        print(f"Post '{post_id}' is in '{state}', not '{from_state}'. Not moved.")
        return 1
    dest = QUEUE / to_state / post_id
    if dest.exists():
        print(f"A post with id '{post_id}' already exists in '{to_state}'. Not moved.")
        return 1
    meta = load_post(folder)
    meta["status"] = to_state
    if stamp_key:
        meta[stamp_key] = now_iso()
    if to_state == "approved":
        meta["approved_by"] = "Gurwinder"
    if to_state == "pending" and from_state == "approved":
        # A WAIT cancels an approval. Clear the stamps so the poster
        # can never treat this package as still approved.
        meta.pop("approved_by", None)
        meta.pop("approved_at", None)
    save_post(folder, meta)
    shutil.move(str(folder), str(dest))
    print(f"Moved '{post_id}': {from_state} -> {to_state}")
    return 0


def cmd_status() -> int:
    print("Approval queue status")
    total = 0
    for state in STATES:
        count = len(list(iter_packages(state)))
        total += count
        print(f"  {state:9s} {count}")
    print(f"  {'total':9s} {total}")
    return 0


def main(argv) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd = argv[1]
    if cmd == "list":
        return cmd_list(argv[2] if len(argv) > 2 else "pending")
    if cmd == "status":
        return cmd_status()
    if cmd in ("approve", "reject", "unapprove"):
        if len(argv) < 3:
            print(f"Usage: queue.py {cmd} <post-id>")
            return 2
        if cmd == "approve":
            return move(argv[2], "pending", "approved", "approved_at")
        if cmd == "reject":
            return move(argv[2], "pending", "rejected", "rejected_at")
        return move(argv[2], "approved", "pending", "wait_at")
    print(f"Unknown command '{cmd}'.")
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
