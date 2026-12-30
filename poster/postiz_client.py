#!/usr/bin/env python3
"""Postiz poster client for Shine Craft social media posts.

Reads ONE approved post package (a folder with post.json + the video file)
and sends it to Postiz Cloud, which posts it to the package's channels.

Safety rules built in:
  - The API key comes ONLY from the environment variable POSTIZ_API_KEY.
    It is never written in this file. Never hardcode a key here.
  - The package must be approved first: post.json must carry
    "approved_by": "Gurwinder". Unapproved packages are refused.
  - --dry-run prints exactly what WOULD be sent and sends nothing.
    Dry-run works with no key and no network.

Usage:
  python3 poster/postiz_client.py --package queue/pending/<post-id> --dry-run
  python3 poster/postiz_client.py --package queue/approved/<post-id>

Live mode needs (see SETUP.md):
  - POSTIZ_API_KEY set in the environment (or in a local .env you export).
  - Real Postiz channel IDs filled into config/channels.json
    (the postiz_channel_id fields). TODO markers below show where
    the live values are used.
"""

import argparse
import json
import os
import sys
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
POSTIZ_API_BASE = "https://api.postiz.com/public/v1"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def load_channels() -> dict:
    data = load_json(REPO / "config" / "channels.json")
    channels = {c["id"]: c for c in data.get("channels", [])}
    for c in data.get("not_connected", []):
        channels[c["id"]] = c
    return channels


def build_payload(package: Path, channels_cfg: dict):
    """Build the Postiz create-post payload for a package.

    Returns (payload, warnings). Nothing is sent here.
    """
    meta = load_json(package / "post.json")
    video_file = meta.get("video_file", "")
    warnings = []

    integrations = []
    for channel_id in meta.get("channels", []):
        cfg = channels_cfg.get(channel_id)
        if cfg is None:
            warnings.append(f"channel '{channel_id}' is not in config/channels.json")
            continue
        postiz_id = cfg.get("postiz_channel_id", "")
        if not postiz_id:
            # TODO(live setup): after the one-time connect sitting, paste
            # each channel's real Postiz ID into config/channels.json.
            postiz_id = f"TODO-postiz-id-for-{channel_id}"
            warnings.append(
                f"channel '{channel_id}' has no Postiz ID yet (SETUP.md step 2)"
            )
        integrations.append({"id": postiz_id, "channel": channel_id})

    # TODO(live): Postiz expects the media uploaded first (upload endpoint)
    # and referenced by its returned id. In dry-run we show the local file.
    payload = {
        "type": "schedule",
        "date": meta.get("scheduled_time", ""),
        "shortLink": False,
        "posts": [
            {
                "integration": {"id": integ["id"]},
                "value": [
                    {
                        "content": meta.get("caption", ""),
                        "image": [f"TODO-uploaded-media-id-for-{video_file}"],
                    }
                ],
            }
            for integ in integrations
        ],
    }
    return meta, payload, warnings


def check_approved(meta: dict, dry_run: bool) -> None:
    if meta.get("approved_by") != "Gurwinder":
        msg = (
            "REFUSED: this package is not approved. post.json must carry "
            '"approved_by": "Gurwinder" before anything is sent. '
            "Nothing posts without his approval."
        )
        if dry_run:
            print(msg + " (dry-run preview continues so the payload can be checked)")
        else:
            print(msg)
            sys.exit(1)


def dry_run(package: Path) -> int:
    channels_cfg = load_channels()
    meta, payload, warnings = build_payload(package, channels_cfg)
    check_approved(meta, dry_run=True)

    video_path = package / meta.get("video_file", "")
    print("DRY RUN - nothing will be sent.")
    print(f"Package:        {package.name}")
    print(f"Video file:     {meta.get('video_file', '?')} "
          f"({'found' if video_path.exists() else 'not present - placeholder ok for preview'})")
    print(f"Scheduled time: {meta.get('scheduled_time', '?')}")
    print(f"Channels:       {', '.join(meta.get('channels', []))}")
    print("Would POST to:  " + POSTIZ_API_BASE + "/posts")
    print("Payload:")
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    for w in warnings:
        print(f"WARNING: {w}")
    if not os.environ.get("POSTIZ_API_KEY"):
        print("NOTE: POSTIZ_API_KEY is not set. Fine for dry-run. "
              "Live sending needs the key (SETUP.md step 3).")
    return 0


def send(package: Path) -> int:
    api_key = os.environ.get("POSTIZ_API_KEY")
    if not api_key:
        print("REFUSED: POSTIZ_API_KEY is not set. See SETUP.md step 3.")
        return 1
    channels_cfg = load_channels()
    meta, payload, warnings = build_payload(package, channels_cfg)
    check_approved(meta, dry_run=False)
    for w in warnings:
        print(f"WARNING: {w}")
    if any("TODO" in json.dumps(p) for p in payload["posts"]):
        print("REFUSED: payload still has TODO placeholders "
              "(channel IDs / media upload not done). Finish SETUP.md first.")
        return 1

    # TODO(live): upload the video first via POSTIZ_API_BASE + "/upload",
    # then replace the media placeholder in the payload with the returned id.
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        POSTIZ_API_BASE + "/posts",
        data=body,
        method="POST",
        headers={
            "Authorization": api_key,
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        result = json.loads(resp.read().decode("utf-8"))
    print("Postiz accepted the post:")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print("Next: verify each channel live, save links into post.json, "
          "then move the package to queue/posted/.")
    return 0


def main(argv) -> int:
    parser = argparse.ArgumentParser(description="Send an approved post package to Postiz.")
    parser.add_argument("--package", required=True, help="Path to the post package folder")
    parser.add_argument("--dry-run", action="store_true",
                        help="Print what would be sent. Sends nothing.")
    args = parser.parse_args(argv[1:])

    package = Path(args.package)
    if not package.is_absolute():
        package = REPO / package
    if not (package / "post.json").exists():
        print(f"No post.json in {package}")
        return 2
    if args.dry_run:
        return dry_run(package)
    return send(package)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
