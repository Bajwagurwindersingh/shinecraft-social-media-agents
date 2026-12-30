# One-Time Setup

Do these steps once. After that, the system runs day to day.
Nothing here is done until Gurwinder says go.

## Step 1 — Postiz Cloud, Team plan

- Go to postiz.com and sign up for the **Cloud Team plan**.
- Cost: US$39 a month — about **A$60 a month**.
- Team is the right size: 10 channels, unlimited posts, full API.
- Do NOT use the free self-hosted version.
  Reason: with our own copy, TikTok posts come out private.
  The cloud version uses Postiz's approved TikTok app, so posts are public.

## Step 2 — Connect the six channels (one sitting)

Do this in one sitting, with Gurwinder's phone beside him.
Some channels ask for a tap or a code on the phone. This is one time only.

Connect these six, for Shine Craft Detailing Hub:

1. Instagram — @shinecraftdetailinghub
2. Facebook Page — Shine Craft Detailing Hub
3. TikTok — @shinecraftdetailinghub
4. YouTube — @shinecraftdetailinghub (Shorts)
5. Threads — @shinecraftdetailinghub
6. Google Business Profile — Shine Craft Detailing Hub

After each channel connects, copy its channel ID from Postiz
and paste it into `config/channels.json`, in the `postiz_channel_id` field.

Note: Seerat's Instagram cannot be connected. Meta says her account
is "not eligible". Leave it out. Her Instagram stays phone-only.

## Step 3 — Add the API key

1. In Postiz, open Settings and copy the API key.
2. On the computer that runs the poster, set the key like this:

```
cp .env.example .env
```

3. Open `.env` and paste the key after `POSTIZ_API_KEY=`.
4. Never share the key. Never put it in the code.
   The `.env` file is in `.gitignore`, so it never goes to GitHub.

## Step 4 — The proof test (do this before trusting anything)

1. Make one real Shine Craft video, the normal way.
2. Put it in the queue as a post package (see `queue/README.md` format —
   or copy the sample in `queue/pending/sample-welcome/`).
3. Run the dry run first. It prints what would be sent. Sends nothing.

```
python3 poster/postiz_client.py --package queue/pending/<post-id> --dry-run
```

4. Gurwinder approves the post (`scripts/queue.py approve <id>`).
5. Send it for real, and watch all six channels.
6. Open each channel and check the video is really there.

**Only if all six posts land is the system trusted.**
If the test fails, we stop. The fallback is Metricool Advanced
(about A$82 a month), which has an approve button built in.
No second payment before the first one is proven.

## Day-to-day use

- New video ready → make a post package in `queue/pending/`.
- Gurwinder looks → `queue.py approve <id>` or `queue.py reject <id>`.
- Poster runs on approved packages → posts via Postiz → package moves
  to `queue/posted/` with the live links saved in `post.json`.
- Check the counts any time: `queue.py status`.
