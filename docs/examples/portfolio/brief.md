# Brief: dry-portfolio

## 1. What you said
> every portfolio site looks like the same ai garbage, purple gradients and 'elevate your brand' crap. im a 3d artist and i want mine to actually feel like me not some template. also it has to load fast my old one took forever

## 2. What we heard
- **"same ai garbage" means it can't look like a template.** No centred gradient hero, no three-card grid, no glass cards, no stock section stack. The layout comes from the work itself.
- **"purple gradients" means no trendy colour.** Purple and gradients are banned. The palette is neutral and the one accent colour is taken from your own lead render.
- **"'elevate your brand' crap" means no marketing copy.** Short, plain words in your voice: "work", "about", "contact". No taglines, no buzzwords, no invented praise.
- **"feel like me" means the work sets the look.** Renders shown big and uncropped, with real captions (what it is, the tools, the year). A visitor should be able to tell whose site it is with the name hidden.
- **"my old one took forever" means speed is a hard requirement.** Images are optimised and lazy-loaded. There's no 3D or video intro. Turntables and video load only when someone clicks. It should be fast on a phone.

## 3. Kind
**`website`**. Confidence: high (about 95%). It's a portfolio, which this playbook covers directly.
Later option: `3d-blender`, for turntable renders or web-ready glTF exports of your pieces once the site is live.

## 4. Audience and feel
- **For:** art directors, studio leads, recruiters and clients who look at dozens of portfolios quickly and decide within a few seconds. Your peers come second.
- **Mood words:** **raw, quiet, confident.** The work is loud and the site isn't.
- **Direction (for the designer to confirm):** a Brutalist base, which suits "raw" and the anti-slick attitude, plus one borrowed trait from Luxury minimal: one big piece per screen with lots of space around it. Off-white or near-black, a grotesk with a mono for captions, visible grid lines, default-looking links, no shadows, no rounded cards. One accent colour sampled from your lead render.
- **References:** Yale School of Art (art.yale.edu) for the raw, unpolished-on-purpose structure. Are.na (are.na) for a quiet interface that lets the content carry the page.

## 5. Must / Won't
**Must (smallest version that would delight you)**
- One page with a fixed-width text column and a big work area:
  1. Your name and one plain line saying what you make. The first piece is visible above the fold, even on a phone.
  2. A **work** section with 6–8 pieces, shown large. Each has a title, year, tools and a one-line note. Pieces can open a detail view with 2–4 extra images (wireframe, breakdown, close-up).
  3. **About**: 2–4 sentences in your voice, plus a CV/résumé link slot.
  4. **Contact**: an email you can see and copy, plus 1–3 profile links (ArtStation, Instagram and so on).
- Work data lives in one file (`src/content/work.json`). Adding a piece means dropping in an image and adding one entry, with no code changes.
- An image pipeline that turns each source render into AVIF and WebP at three sizes, with `width`/`height` set so nothing jumps while the page loads.
- Optional per-piece turntable or video: a poster image and a "play" button. Nothing loads until it's clicked.
- Plain HTML/CSS with a few lines of vanilla JS. No front-end framework.

**Won't (non-goals for v1)**
- No WebGL or Three.js hero, no 3D intro, no preloader, no scroll-jacking.
- No purple, no gradients, no glassmorphism, no emoji, no generic icon bullets.
- No taglines, "passionate creative", testimonials, client logo wall or invented stats.
- No blog, CMS, shop, contact form backend or analytics.
- No embedded interactive model viewer in v1. It's a later option, click-to-load only.
- No custom domain or hosting setup unless you ask. We'll deliver a static build that's ready to deploy.

## 6. Content
**What we have:** only your words above. Nothing else is real yet, so everything below is a marked placeholder and nothing is invented.

| Slot | Placeholder used in the build |
|---|---|
| Name | `[NAME: your name or handle]` |
| One-liner | `[COPY: what you make, in your words, e.g. "3D characters and environments"]` |
| Lead piece (sets the accent colour) | `[RENDER: your strongest piece, at least 2400 px wide]` |
| Work pieces 2–8 | `[RENDER: piece N]` + `[COPY: title / year / tools / one line]` |
| Breakdown images (optional) | `[RENDER: wireframe / clay / close-up for piece N]` |
| Turntable or video (optional) | `[VIDEO: piece N turntable, mp4]` |
| About | `[COPY: 2–4 sentences about you, your speciality, where you're based if you want]` |
| CV | `[FILE: cv.pdf]` |
| Email | `[EMAIL: contact address]` |
| Profiles | `[LINK: ArtStation]`, `[LINK: Instagram]`, `[LINK: other]` |

Placeholder renders are flat grey frames labelled in mono text with the correct aspect ratio. No stock images and no AI-generated "3D art".

## 7. How we'll know it's good
1. On a mid-range phone over a throttled 4G connection, the first piece of work appears in under 2.5 s (LCP), and Lighthouse mobile performance is at least 95.
2. Total transfer on first load is under 500 KB, excluding images below the fold. No JS framework bundle, and JS is under 15 KB.
3. Every render is served as AVIF/WebP with responsive `srcset` and explicit dimensions. CLS is under 0.05.
4. No video or 3D asset is requested until the visitor clicks its play control (checked in the network panel).
5. The work section is the first content after the name and is visible at 375 px without scrolling. Each piece shows title, year and tools.
6. `slop.py` passes with zero failures. The page has no purple hues, no gradients and none of the banned words. Visual check: no centred-hero plus card-grid stack.
7. Adding a new piece needs only an image file plus one entry in `work.json`. Tested by adding a ninth piece.
8. Contact email is visible as plain text and copyable, reachable from every screen in two moves or fewer.

It also has to meet the playbook quality bar (`playbooks/website/quality.md`): every rubric criterion scores 4 or higher, screenshots at 375/768/1440 px, axe shows 0 serious or critical issues, 0 console errors, no broken links, no horizontal scroll, contrast at least 4.5:1, plus title, meta, lang, favicon and alt text.

## 8. Assumptions
- It's a single-page site with an optional detail view per piece, not a multi-page site.
- The site's job is to win work (jobs and freelance alike), so the layout puts work first and keeps contact visible.
- Brutalist base with a quiet, generous layout. The designer can swap to Swiss grid if your renders call for it.
- The base is near-white and near-black. The single accent is sampled from your lead render and is never purple.
- There's no 3D in the hero. Turntables and video are click-to-load.
- Static build (plain HTML/CSS plus a small build script for images). It deploys anywhere: Netlify, Cloudflare Pages or GitHub Pages.
- The copy is short and plain, and lowercase where it suits (nav labels, captions), to match how you write.
- 6–8 pieces at launch. Quality over quantity.
- English only. No cookies, no analytics, no contact form.

## 9. Questions
1. **Can you send your 6–8 best renders, with title, year and tools for each, plus your name or handle?** They set the colour and the whole look.
   *Default:* we build with labelled grey placeholders and a neutral accent, and swap your renders in later.
2. **What kind of 3D do you make: characters, environments, hard-surface, product, abstract or motion?** This changes how big and in what proportion pieces are shown, e.g. portrait character turnarounds versus wide environments.
   *Default:* a mixed grid that handles both portrait and landscape renders without cropping.
3. **Do you want turntables or video on the site?**
   *Default:* yes as an option. Each piece can have a click-to-play turntable video, and nothing loads until it's clicked.
