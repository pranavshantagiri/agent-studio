# Brief: dry-discord

## 1. What you said
> something for my discord community idk, like a place where people can see whats going on

## 2. What we heard
- Things get lost in Discord channels. Members need **one page that shows what's happening now and next**, readable in about 5 seconds.
- It has to **stay fresh by itself**. The live parts come from Discord, so nobody has to remember to update a page.
- Setup has to be **light**: a couple of toggles and one ID, no bot installs, OAuth or server admin work before day one.
- It should feel like **your server**, not a SaaS template. Use the server's own name, icon and voice.
- It should **send people back into Discord**, with a big "join / open server" button, and not try to replace it.

## 3. Kind
**`web-app`**, confidence: medium-high. It's a small live dashboard that reads Discord data. It is not a marketing site.
Later option: `website`, if what you actually want is a static "about our server" landing page.

## 4. Audience and feel
- **For:** server members, mostly casual check-ins and lurkers, plus you and your mods, who need it to keep itself current.
- **Mood:** alive, cozy, at-a-glance.
- **References:** the Discord server widget / invite embed (familiar and live), and a train station departures board (now / next, readable from across the room).

## 5. Must / Won't
**Must (v1)**
- A single page in three bands: **Happening now** (who's online, who's in which voice channel, pulled live from the Discord server widget and refreshed every 60 s), **Up next** (upcoming events), and **Recent** (latest announcements/news).
- Server name, icon and member-online count come from Discord, not hard-coded.
- A prominent "Open in Discord" / invite button.
- Events and announcements come from one small, plain-text `happenings.json` file that a mod edits. It has clear examples and comments, and the page shows "last updated X ago" so staleness is visible.
- Friendly empty and error states ("nobody's around rn", "widget is off, here's how to turn it on").
- Mobile-first, since most people will open it from a phone link in Discord.
- Deployable as static files (GitHub Pages / Netlify / Cloudflare Pages) with no server.

**Won't (v1)**
- No Discord bot, no OAuth, no login.
- No posting or chatting from the page, and no message history mirroring.
- No analytics, leaderboards, XP or member profiles.
- No invented community lore, theme art or fake members.
- Auto-syncing Discord *Scheduled Events* needs a bot token and a tiny serverless function. It's a v2 option, not v1.

## 6. Content
What we have: nothing yet beyond the prompt. Everything else is live data or a marked placeholder.
- **Server ID**: `[PLACEHOLDER: your Discord server ID]`. Live data needs it. Until then the page runs on clearly labelled demo data.
- **Invite link**: `[PLACEHOLDER: permanent invite URL]`. The widget's own instant invite is used if one is set.
- **One-line tagline** under the server name: `[PLACEHOLDER: what your server is about, in one line]`.
- **Events**: `[PLACEHOLDER: 1–3 real upcoming events]` in `happenings.json`.
- **Announcements**: `[PLACEHOLDER: 1–3 recent announcements]` in `happenings.json`.
- UI microcopy (labels, empty states) is written by us in a casual mod voice, lowercase-friendly, and contains no claims about your community.
- No lorem ipsum, no fake testimonials, no fake member names outside an obviously labelled demo mode.

## 7. How we'll know it's good
1. With a valid server ID and the widget enabled, the page shows the real server name, icon, online count and voice channel occupants within 2 s of load.
2. Live data refreshes every 60 s without a page reload, and "updated X ago" is visible.
3. Editing `happenings.json` (adding an event) shows up on the next load with no build step. Past events drop off on their own.
4. If the widget is disabled or the ID is wrong, the page shows a friendly how-to-fix message instead of a blank page or console error.
5. At 375 px a first-time visitor can tell "what's happening now" and "what's next" without scrolling past the first screen.
6. The "Open in Discord" button is reachable in one tap from the top of the page.
7. The README gets a non-technical mod from zero to deployed in 15 minutes or less (toggle widget, paste ID, deploy).
8. Playbook quality bar: the primary journey (load, read now/next, tap join) passes end to end in Playwright, with zero console errors, axe at 0 serious issues, and a keyboard-only pass.

## 8. Assumptions
- "What's going on" means who's around now, upcoming events and recent announcements.
- Live data comes from Discord's public server widget (Server Settings > Widget > enable). It needs no bot and no token, only the server ID.
- We assume the widget JSON endpoint can be fetched directly from the browser. If CORS blocks it, we add a one-file serverless proxy.
- Events and announcements are hand-edited in one JSON file for v1. Bot-synced scheduled events are v2.
- The look is neutral and dark, Discord-adjacent without copying Discord's branding, and the accent colour is pulled from the server icon.
- Plain static build (Vite + vanilla TS or similar), no framework-heavy stack and no backend.
- Hosted free on a static host, and you'll share the link in a pinned message or channel topic.
- English only.
- Demo mode with obviously fake, labelled data is on until a server ID is set.

## 9. Questions
1. **What's your server ID, and is it OK to turn on the server widget?** The ID is safe to share and the widget is read-only. *Default:* we build on labelled demo data and the README shows you how to switch it on.
2. **Besides who's on, events and announcements, is there one other thing your people constantly ask about** (e.g. stream status, game nights, a project's progress)? *Default:* just those three bands.
3. **Is hand-editing a small file for events OK, or do you already use Discord's Scheduled Events and want those synced automatically?** That needs a bot token. *Default:* the file for v1, with bot sync as v2.
