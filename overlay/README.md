# Streamer mode: overlay, control page, audience polls

Stream the AI studio working. Viewers see live worker cards, the team chat, progress and
spend; you steer from a private control page; Twitch chat can vote in polls you write.
Standard library only. Binds to `127.0.0.1` and nothing else.

```
python overlay/server.py [--port 7777] [--twitch CHANNEL] [--project SLUG]
```
It prints two URLs:

| URL | Use |
|---|---|
| `http://127.0.0.1:7777/` | the overlay (OBS Browser Source) |
| `http://127.0.0.1:7777/control` | your control page (keep it off stream) |

`--project` picks the project to show; by default the most recently updated one in `projects/`.

## OBS setup
1. Sources, `+`, **Browser**. URL `http://127.0.0.1:7777/`, width **1920**, height **1080**. No custom CSS needed:
   the page background is transparent.
2. Variants: `?layout=bar` is a compact bottom bar (progress, agent actions, poll above it);
   `?layout=side` is a right-hand sidebar (use a 1920x1080 source and it overlays the edge).
3. The overlay shows: studio title and project, done/total tasks, one card per active worker
   (state, type/department, task, current action, which flashes when it changes), the last
   ~8 team-chat lines, "approx. $x API-equivalent" when `.runtime/usage-summary.json` exists
   (nothing is shown when it does not), and the active poll with live bars. It refreshes every 1.5 s.

## Control page
Open `/control` in a normal browser window (not as an OBS source).
- Per worker: **Pause**, **Resume**, **Stop**, and a **Redirect** box with new instructions.
  Global **Pause all / Resume all**. These write orders to `.runtime/control.jsonl` with
  `by: "streamer"`; see `docs/CONTROL.md` (orders take effect at a worker's next tool call).
- **Audience poll**: write a question and 2 to 5 options, **Open poll**, **Close poll**.
- After closing: **Apply winner as redirect to** a target you choose (an order with
  `by: "streamer-poll"`) and **Post winner to team chat** (a line from `audience`).
  Nothing happens until you click one of those.

## Twitch polls
`python overlay/server.py --twitch yourchannel` joins chat read-only through anonymous IRC
(`justinfan...` nickname over TLS, no token, no account, never sends a message). It reconnects
with backoff. The only chat text it understands is `!vote N` (N from 1 to 9) while a poll is open:

- one vote per username per poll, **first vote wins** (later votes by the same name are ignored);
- out-of-range numbers and every other message are discarded and never stored or forwarded;
- ties go to the lowest option number.

## Safety model
- Chat can only increase counters for options **you** wrote. Viewer text never reaches an agent,
  the channel, the control file or the pages.
- Nothing reaches agents without your click on the control page.
- The server listens on loopback only and rejects requests whose `Host` or `Origin` is not
  `127.0.0.1` / `localhost` (this also blocks DNS rebinding and other websites).
- All POSTs need `X-Studio-Token`, a random token made at each start, saved in
  `.runtime/overlay-token` and embedded only in the `/control` page. Bodies over 16 KB are refused.
- Agent and viewer text is rendered with `textContent` (never `innerHTML`), the JSON API escapes
  `< > &`, and pages carry a strict Content-Security-Policy.
- Anyone who can read `.runtime/` on your machine can read the token; don't share that folder on stream.

Files: `server.py` (HTTP), `polls.py` (poll state in `.runtime/polls.json`), `twitch.py` (chat),
`overlay.html`, `control.html`. Tests: `tests/test_overlay.py`.
