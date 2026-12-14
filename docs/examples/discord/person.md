# Person: dry-discord

> Verbatim: "something for my discord community idk, like a place where people can see whats going on"

## Who is asking
- Someone who runs, or helps run, a Discord community ("my discord community"). The size, topic and their role (owner, mod, organiser) are not stated.
- What they want done: give members one place to "see whats going on". Inference: things get buried in channels today (announcements, events, who's around, what's new), and people miss them or keep asking.
- "idk" and the loose wording suggest they haven't pictured the product and want the studio to propose a shape. Inference: they won't respond well to a long spec or heavy setup.

## Who it's for
- The community's members, both regulars and lurkers. Inference: a lot of them are casual and check in now and then.
- They need to feel that the community is alive and they aren't out of the loop. What they do: open it, see what's happening now and next within seconds, then jump back into Discord.
- A second audience is the person asking (and any mods). It has to be easy for them to keep it current, or it goes stale.

## What they care about
- **At-a-glance clarity**: "see whats going on" makes freshness and scannability the core requirements. Navigating menus to find things is a failure.
- **Low effort**: the casual tone and "idk" mean they want something that mostly runs itself. Inference: pulling from Discord automatically (events, announcements, activity) beats manual posting.
- **Belonging**: it's "my community", so it should feel like theirs and not like a generic SaaS dashboard.

## What would disappoint them
- A pretty page that's empty or out of date a week later because someone has to update it by hand.
- A corporate or template look (stock hero, "Welcome to our community!" filler) that doesn't sound like a Discord server.
- Heavy setup: bot permissions, OAuth, hosting chores they don't understand, all for a "something" they weren't sure about.
- Something that competes with Discord instead of pointing people back to it.

## Voice
- Casual, lowercase-friendly, short lines, light humour. Talks like a mod in #announcements, not like a brand.
- Uses Discord vocabulary: server, channels, events, roles, "who's on", "happening now".
- Mood words: **alive, cozy, at-a-glance**.

## Unknowns that matter (with defaults)
1. **What "what's going on" means** (events, announcements, member activity, game/stream status, projects?).
   Default: a single "now / next / recent" page with upcoming events, latest announcements and who's online, because that covers the common meaning with the least guessing.
2. **Data source: live Discord integration or manual?**
   Default: read-only Discord data (server widget plus scheduled events, via a bot token they provide), with a simple manual fallback file. Live data is the whole point, and the read-only scope keeps the permissions ask small. Needs the user's credentials, so flag it as a blocker and don't guess.
3. **Community identity (name, theme, look)**.
   Default: pull the server name, icon and accent colour from Discord and keep the styling neutral and swappable. Don't invent a theme or lore for a community we know nothing about.

## Notes
- Every fact about the community (name, size, topic, games) is unknown. Do not make any of it up in copy or mock data. Label placeholders clearly as placeholders.
