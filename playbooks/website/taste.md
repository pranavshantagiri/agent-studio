# Website taste guide

Read this before you write `.studio/design.md`. Pick **one** archetype, say why in one line, then commit.
A site that feels like nobody in particular reads as made by AI. A site that feels like one specific person
or place does not.

## The 8 archetypes

### 1. Editorial
- **Fits:** thoughtful, literate, considered, journalistic. Writers, researchers, studios with a point of view, long-form case studies.
- **Type:** serif display + serif or grotesk body. Pairings: Fraunces + Newsreader · Instrument Serif + Inter Tight · Source Serif 4 + IBM Plex Sans.
- **Palette:** paper off-white (#F6F3EE), near-black ink (#161514), one ink accent used sparingly (oxblood #7A1E1E or deep blue #1F3A93).
- **Layout:** a text column of 60–72 characters, big headlines that break lines on purpose, pull quotes, drop caps, captions under images, dated bylines, real footnotes.
- **Motion:** almost none. Fades on images, underline draw on links, 200 ms.
- **References:** The Pudding (pudding.cool), Stripe Press (press.stripe.com), The New York Times Magazine.
- **Pitfalls:** walls of grey text with no rhythm; serif body at 15 px (go 18–21 px); an "editorial" site with nothing to read.

### 2. Brutalist
- **Fits:** raw, loud, honest, anti-corporate. Artists, zines, collectives, music, people who hate "slick".
- **Type:** one grotesk or mono in two weights, very big and very small. Archivo Black + Space Mono · Inter Tight 900 + JetBrains Mono · system `Times New Roman` + `Courier` (deliberately).
- **Palette:** white and black plus one clashing primary (#0000FF, #FF3B00, #00FF66). No tints, no shadows.
- **Layout:** visible borders and grid lines, raw HTML elements (default underlined links, plain tables), content flush to the edges, overlap allowed.
- **Motion:** none or abrupt (no easing, instant state swaps, marquee at most once).
- **References:** brutalistwebsites.com (the collection), Yale School of Art (art.yale.edu), Bloomberg Businessweek's feature pages.
- **Pitfalls:** brutal is not broken: focus states, contrast and mobile layout still have to work; don't fake it with one thick border on a SaaS template.

### 3. Swiss grid
- **Fits:** precise, rational, calm, trustworthy. Architects, engineers, consultancies, museums, data-heavy portfolios.
- **Type:** one neo-grotesk in 2–3 weights, left-aligned, flush-left ragged-right. Inter Tight · Schibsted Grotesk · Hanken Grotesk; IBM Plex Mono for data.
- **Palette:** white, black, one signal colour (Swiss red #E30613 or a single blue), greys only from the black.
- **Layout:** a visible 12-column grid, asymmetric placement, large numerals, generous white space, image crops that respect the column edges, nothing centred.
- **Motion:** precise and short: 150–250 ms slides along one axis, ease-out.
- **References:** Pentagram (pentagram.com), Experimental Jetset (experimentaljetset.nl), Vignelli's *The Vignelli Canon* (book, free PDF).
- **Pitfalls:** sterile and interchangeable with every other startup; fix it with one bold scale jump and real photography.

### 4. Playful / illustrated
- **Fits:** friendly, warm, cheeky, approachable. Kids, education, community projects, small food brands, apps for non-experts.
- **Type:** rounded or quirky display + clean body. Fredoka + Nunito · Bricolage Grotesque + Figtree · Shantell Sans for notes + Lexend.
- **Palette:** a warm base (cream #FFF4E0), 2–3 saturated but not neon colours (tomato #FF5A36, teal #1E9C8A, sun #FFC53D), dark ink not pure black.
- **Layout:** custom illustration or hand-drawn shapes carry the page; tilted stickers, wobbly dividers, big rounded buttons, characters.
- **Motion:** springy (overshoot 1.1–1.2), small idle wiggles, hover bounces, 250–400 ms.
- **References:** Mailchimp's brand site (Freddie and Cooper), Headspace, Duolingo.
- **Pitfalls:** stock 3D blob people and generic undraw-style illustration; childish when the audience is adults; motion that never stops.

### 5. Luxury minimal
- **Fits:** quiet, premium, slow, tactile. Fashion, skincare, hotels, high-end craft, architecture, jewellery.
- **Type:** fine serif or high-contrast display + small tracked sans. Cormorant Garamond + Manrope · Bodoni Moda + Work Sans · EB Garamond + Inter (small caps, +0.08em tracking).
- **Palette:** stone, sand, bone (#EDE8E0, #CFC6B8), charcoal text (#2A2826), no saturated accent; colour comes from photography.
- **Layout:** one huge image per screen, tiny text, extreme white space, slow vertical pacing, product as the hero.
- **Motion:** slow fades and gentle parallax, 600–900 ms, ease-in-out. Never bouncy.
- **References:** Aesop (aesop.com), Hermès (hermes.com), Cereal magazine.
- **Pitfalls:** grey-on-beige that fails contrast; tiny text that is unreadable on phones; looking luxurious with nothing to buy or book.

### 6. Retro / terminal
- **Fits:** nerdy, nostalgic, hacker, lo-fi, tongue-in-cheek. Developers, indie games, synth/music, tools, personal sites.
- **Type:** mono everywhere or a pixel display + mono body. VT323 + IBM Plex Mono · Silkscreen + JetBrains Mono · Space Mono alone.
- **Palette:** pick one era: phosphor green on black (#33FF66 on #0B0F0A), amber (#FFB000 on #120C00), or classic Mac (black on #FFFFFF with 1-bit dithering).
- **Layout:** windows, prompts, ASCII rules, keyboard shortcuts, fixed-width columns, blinking cursor as the single focal point.
- **Motion:** steps not curves (`steps()` easing), typing effects only once, CRT flicker off by default.
- **References:** Poolsuite (poolsuite.net), Berkeley Graphics (berkeleygraphics.com), Hacker News (plain on purpose).
- **Pitfalls:** gimmick over content; scanlines killing readability; mono body text at long line lengths (keep ≤ 70 ch).

### 7. Organic / craft
- **Fits:** handmade, earthy, local, honest, seasonal. Bakeries, farms, barbers, potters, cafés, outdoor brands, therapists.
- **Type:** warm serif with character + humanist sans. Young Serif + Figtree · Fraunces (soft, wonky axis on) + Work Sans · Gloock + Source Sans 3.
- **Palette:** from the real place: clay (#B5562C), moss (#4F5D2F), oat (#F1E9DA), bark text (#2E2620). Sample colours from the person's own photos.
- **Layout:** real photos of real hands and rooms, textured backgrounds (paper, linen) at low opacity, hand-written notes, opening hours and address in plain view.
- **Motion:** soft and slow, 300–500 ms fades; nothing techy.
- **References:** Patagonia (patagonia.com), Kinfolk (kinfolk.com), Tartine Bakery (tartinebakery.com).
- **Pitfalls:** rustic cliché (fake wood, mason jars); stock photos of someone else's bread; hiding the phone number.

### 8. Bold product
- **Fits:** confident, sharp, fast, ambitious. Software products, hardware launches, startups, events.
- **Type:** tight heavy grotesk display + neutral body + mono for specs. Inter Tight 800 + Inter · Unbounded + Geist · Space Grotesk + IBM Plex Mono.
- **Palette:** one owned colour, not purple-blue: signal orange (#FF4F00), acid (#D4FF3A), electric red (#FF2E2E); a near-black (#0D0D0D) or warm white base.
- **Layout:** the real product (screenshots, UI, renders) is the hero at full size, huge headline, spec tables, one feature per screen with a real demo, not icon cards.
- **Motion:** purposeful demos: UI that animates the actual workflow, scroll-linked reveals, 200–400 ms.
- **References:** Linear (linear.app), Stripe (stripe.com), Nothing (nothing.tech), Teenage Engineering (teenage.engineering).
- **Pitfalls:** this is the archetype AI defaults to; without a real product shot and an owned colour it collapses into the template.

## Choosing from the brief
Take the 3 mood words from `.studio/brief.md` and map them:

| Mood words | Archetype |
|---|---|
| thoughtful, literate, calm, writerly | Editorial |
| raw, loud, rebellious, unpolished | Brutalist |
| precise, rational, clean, systematic | Swiss grid |
| friendly, fun, warm, cheeky, kid-friendly | Playful / illustrated |
| premium, quiet, elegant, slow | Luxury minimal |
| nerdy, nostalgic, hacker, lo-fi | Retro / terminal |
| handmade, earthy, local, cosy, honest | Organic / craft |
| confident, fast, ambitious, sharp | Bold product |

Rules:
- Two words pointing at one archetype wins. A tie: choose the one the **audience** expects least from the category (a law firm in Swiss grid is expected; in editorial it is memorable), as long as it still fits the mood.
- **Mixing:** one base archetype + at most one borrowed trait, named in design.md ("Organic base, borrows Editorial's long text column"). Never mix palettes or type systems from two archetypes.
- The category does not decide: a barber can be Brutalist, a SaaS can be Organic. The person and the mood decide.
- Write the choice as: archetype, the 3 mood words, one reference, and one sentence on what makes it *this person's* version.

## Make it feel like the person
Read `.studio/person.md` (the empathiser's notes) and `.studio/brief.md` before choosing anything.
- **Their words.** Headlines and copy come from how they talk. "We cut hair. Walk in, no fuss." beats "Premium grooming experiences". Quote them; keep their slang.
- **Their pictures.** Use their own photos, even phone shots (crop, grade consistently, duotone if weak). A placeholder is marked `[PHOTO: the shop front, morning]`, never a stock substitute.
- **Their specifics.** Real names, prices, hours, street, years, numbers, tools, clients (only if named in the brief). One specific detail per section; a section with no specifics gets cut.
- **Their colours.** Sample the palette from their place, product, or photos before inventing one.
- **Their oddness.** Whatever is unusual about them (the 1972 chair, the dog in the shop, the 400-page thesis) becomes a design element, not something to hide.
- Check: cover the logo. Could this page belong to a competitor? If yes, it is not done.

## Anti-slop list
`checks/slop.py` catches some of these automatically. The critic catches the rest.

**Visual tells**
| Tell | Do instead |
|---|---|
| Purple-to-blue gradient hero, gradient text | A flat owned colour from the archetype palette; gradients only if sampled from a real photo |
| Glassmorphism / blurred cards everywhere | Solid surfaces with one border or elevation rule |
| Inter (or one font) for everything at default weights | The archetype pairing; a real scale jump (display ≥ 3× body) |
| Emoji or generic line icons as bullets | Numbers, real thumbnails, or no bullet |
| Soft drop shadows on every card, 16 px radius on everything | One radius and one shadow rule from design.md, or none |
| Stock photos of smiling teams / laptops / handshakes | The person's photos or marked placeholders |
| Abstract 3D blobs and floating orbs | An image of the actual thing |
| Dark mode with neon glow because it "looks techy" | The archetype's palette, chosen from mood words |

**Layout tells**
| Tell | Do instead |
|---|---|
| Hero → 3 icon cards → testimonial → CTA stack | Structure from the content: a menu, a timeline, a case study, a map, a price list |
| Everything centre-aligned | Left-aligned grid; centre only one focal element |
| Identical section padding and rhythm all the way down | Vary density: one tight section, one airy one, one full-bleed |
| Feature grid of equal boxes | One feature per screen with a real demo or photo |
| Fake logo wall / "Trusted by" with invented brands | Omit, or real clients named in the brief |
| Scroll-triggered fade-up on every element | Motion on 1–3 moments that matter (motion.md) |

**Copy tells**
| Tell | Do instead |
|---|---|
| "Unlock", "elevate", "seamless", "revolutionize", "empower", "next-level" | The plain verb for what it does: "cut", "book", "ship", "fix" |
| "In today's fast-paced world…" | Start with the fact: who, what, where, price |
| "Welcome to our website" | The name and the one-line offer |
| Lorem ipsum, "Your text here" | Real copy from the brief, or `[COPY: …]` placeholders listed for the user |
| Invented testimonials, stats ("10,000+ happy customers") | Real quotes or numbers from the brief, otherwise none |
| Triplets everywhere ("Fast. Simple. Powerful.") | One specific claim with a number or a name |
| Generic CTA "Get started" | What happens next: "Book a chair for Saturday", "Read the thesis (PDF, 2 MB)" |
