# Shine Craft — Social Media Agents

This is our own system for social media videos.
It works like the repos people download from GitHub.
We own it. We can change it any time.

## What it does

The system makes videos and posts them for Shine Craft Detailing Hub.
It works for all six of our channels:

1. Instagram — @shinecraftdetailinghub
2. Facebook Page — Shine Craft Detailing Hub
3. TikTok — @shinecraftdetailinghub
4. YouTube Shorts — @shinecraftdetailinghub
5. Threads — @shinecraftdetailinghub
6. Google Business Profile — Shine Craft Detailing Hub

## How it works — the flow

1. **Research.** An agent finds good topics: what people search for,
   what rivals are posting, and which suburbs to focus on.
2. **Video is made.** An agent makes a short video (9:16, phone shape)
   from real job photos and videos.
3. **The video WAITS.** It goes into the approval queue.
   **Nothing posts yet. Nothing can post yet.**
4. **Gurwinder approves.** He watches the video, reads the caption,
   and says yes or no. His yes is the only key that opens the gate.
5. **It posts everywhere.** After his yes, the poster sends the video
   to all six channels at the set time, through Postiz.
6. **We check.** The poster confirms each post landed and reports the links.

**The big rule: nothing posts without Gurwinder's approval. Ever.**
If he says WAIT after a yes, the send is cancelled. The WAIT always wins.

## What works now

- The approval queue works. Posts can be listed, approved, rejected,
  and counted. See `scripts/queue.py`.
- The agent instruction files are written and ready. See `agents/`.
- The price list and channel list are saved in `config/`.
- The Postiz poster script is written. It can show a dry-run preview
  of exactly what it would send, without sending anything.

## What needs Gurwinder — one-time setup

Three things, one time only. Full steps are in `SETUP.md`.

1. **Postiz Cloud, Team plan** — about A$60 a month.
   This is the posting hub for all six channels.
2. **One sitting to connect the channels.** Phone in hand.
   YouTube, TikTok and Google ask for a tap or a code, one time.
   After that, Postiz holds the connection. No daily phone taps.
3. **One proof test.** One real video, sent to all six channels
   through Postiz. We check each one landed.
   Only after this test passes do we trust the system.

## Folder guide

- `agents/` — one instruction file for each agent (research, video, approval, poster).
- `queue/` — the approval queue. `pending/` waits for Gurwinder.
  `approved/` is ready to post. `posted/` is done. `rejected/` is no.
- `scripts/queue.py` — the queue tool. List, approve, reject, count.
- `poster/postiz_client.py` — sends approved posts to Postiz.
- `config/` — channels and prices, in simple files.
- `SETUP.md` — the one-time setup steps.

## Known limits — the honest part

- **TikTok:** only Postiz's approved cloud app can post in public.
  Our own home-made tools can only post TikTok videos as private.
  That is TikTok's rule, not ours.
- **Seerat's Instagram:** blocked at Meta's side ("not eligible").
  No tool can fix it. Her Instagram stays phone-only for now.
- **Prices:** only the prices in `config/prices.json` may be used.
  They come from the website. Never invent a price.
