# The Approval Queue

Four folders. A post package moves through them in order.
**A package can only be posted from `approved/`. Nothing in
`pending/` can post. That is the whole point of this queue.**

- `pending/` — waiting for Gurwinder. He has not decided yet.
- `approved/` — Gurwinder said yes. The poster may take these.
- `posted/` — posted and checked live. Links are saved in `post.json`.
- `rejected/` — Gurwinder said no. Never posts.

## A post package

One folder per post, named by its post id, for example
`2026-12-31-ceramic-pakenham/`. Inside it:

- `post.json` — the details (below).
- The video file itself (for example `video.mp4`).
  Video files are not stored in git — see `.gitignore`.

### post.json format

```json
{
  "id": "2026-12-31-ceramic-pakenham",
  "status": "pending",
  "created_at": "2026-12-30T09:00:00+11:00",
  "channels": ["instagram", "facebook_page", "tiktok", "youtube_shorts", "threads", "google_business_profile"],
  "caption": "The full caption, exactly as it will post.",
  "scheduled_time": "2026-12-31T18:00:00+11:00",
  "video_file": "video.mp4",
  "service": "ceramic_light",
  "suburb": "Pakenham"
}
```

Channel ids must match the ids in `config/channels.json`.
After approval, the queue tool adds `approved_by` and `approved_at`.
After posting, the poster adds `posted_links` (one link per channel).

## Commands

```
python3 scripts/queue.py list             # what is waiting for Gurwinder
python3 scripts/queue.py approve <id>     # his yes: pending -> approved
python3 scripts/queue.py reject <id>      # his no:  pending -> rejected
python3 scripts/queue.py unapprove <id>   # a WAIT: approved -> pending
python3 scripts/queue.py status           # counts in every folder
```

A WAIT always wins: `unapprove` also wipes the approval stamps,
so an un-approved package can never be posted by mistake.
