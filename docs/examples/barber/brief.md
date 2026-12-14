# Brief: dry-barber

## 1. What you said
> make me a site for my barber shop

## 2. What we heard
- **People need to be able to book, call or find you within 10 seconds on a phone.** "Book", "Call" and "Directions" go above the fold on a 375 px screen, before anything else.
- **It has to look like your shop, not a chain or a template.** Your name, your street, your chairs and your crew carry the page. No stock bearded-guy photos, no "elevate your grooming experience".
- **Hours and prices must be clear and easy to change.** You edit one plain file (no CMS, no login) and the site updates.
- **Nothing gets made up.** Every fact we don't have yet (name, address, hours, prices, photos) shows as a labelled placeholder that you fill in once.
- **It should look legit when someone taps the link from Google Maps or Instagram.** That means it loads fast, looks sharp on mobile, and the title and preview look right.

## 3. Kind
**`website`**, high confidence (about 95%). This is a one-page local business site.
Later option: `web-app`, if you ever want your own booking and queue system instead of linking to the booking app you already use.

## 4. Audience and feel
- **For:** people nearby searching "barber near me" on their phone, and regulars checking hours or booking again.
- **Mood words:** **sharp, warm, local.**
- **References:** Schorem Barbier, Rotterdam (schorem.nl), for a barber shop with a strong identity of its own. Tartine Bakery (tartinebakery.com), for how a local place can put its hours, address and real photos up front without looking like a template.
- **Direction:** a bold modern-classic look. Dark base, one owned accent colour, heavy confident type, and slots for real photos. Two design tokens (accent colour and display font) can push it toward old-school or toward streetwear once we know your vibe. The designer picks the archetype from taste.md. Organic/craft with a sharper type system is the likely fit.

## 5. Must / Won't
**Must (v1, one page):**
1. Hero: shop name, a one-line offer in your voice, and three actions: **Book** (your booking link), **Call** (tap-to-call), **Directions** (map link).
2. Prices: a plain price list (service, price, and time where useful), styled like the board on your wall rather than as cards.
3. Hours and location: opening hours, address, a static map link, walk-in policy.
4. The shop and crew: real photo slots for the shop, the chairs and each barber, with names and an optional Instagram handle.
5. A footer with the name, address, phone and Instagram. A sticky "Book / Call" bar on mobile.
6. All facts live in one file, `src/content/shop.json` (name, address, phone, hours, prices, booking URL, barbers, photos). Editing that file is the only way to update the site.
7. Correct `<title>`, meta description, favicon, Open Graph preview image, and LocalBusiness (`HairSalon`) structured data built from the same content file.

**Won't (v1):**
- No booking system of our own, no payments, no accounts. We link to your existing booking app.
- No CMS, admin panel or blog.
- No testimonials, review counts, star ratings, "trusted by" logos or customer numbers unless you give us real ones.
- No stock photography and no AI-generated photos of people.
- No embedded Google Map iframe (it is heavy and needs an API). A map link plus the address text is enough.
- No multi-page site, shop/products or gift cards.

## 6. Content
**What we have:** only your sentence. Everything below is a placeholder until you fill it in.

| Field | Placeholder (in `src/content/shop.json`) |
|---|---|
| Shop name | `[SHOP NAME]` |
| One-line offer / headline | `[COPY: one line in your words, e.g. how you'd describe the shop to a new customer]` |
| Address | `[ADDRESS: street, city, postcode]` |
| Phone | `[PHONE]` |
| Booking link | `[BOOKING URL: Booksy / Square / Fresha / other]`. If it is empty, the Book button becomes "Call to book". |
| Opening hours | `[HOURS: Mon–Sun, open and close times]` |
| Walk-in policy | `[COPY: e.g. walk-ins welcome / appointment only / walk-ins weekdays]` |
| Prices | `[PRICE LIST: service name, price, time]`. The row structure is shown, but no numbers are invented. |
| Barbers | `[BARBER: name, speciality, Instagram]` × `[NUMBER OF BARBERS]` |
| Instagram | `[INSTAGRAM HANDLE]` |
| Photos | `[PHOTO: shop front]`, `[PHOTO: inside, the chairs]`, `[PHOTO: a fresh cut, close-up]`, `[PHOTO: each barber]` |
| About line | `[COPY: since when, who started it, what's unusual about the place]` |

Placeholders show on the page as visibly labelled blocks, never as lorem ipsum, and the builder writes the full list in `.studio/placeholders.md`.
Interface microcopy that states no facts ("Book a chair", "Call the shop", "Get directions", "Prices", "Hours") is ours to write, in a plain, confident voice.

## 7. How we'll know it's good
1. At 375 px, the shop name and the Book, Call and Directions actions are all visible without scrolling.
2. The Call action is a working `tel:` link, Directions opens a maps URL built from the address, and Book opens the booking URL in a new tab (or falls back to "Call to book" when no URL is set).
3. Changing a price, an hour or the booking URL in `src/content/shop.json` updates the page, the structured data and the meta tags, with no other edits needed.
4. The page has no invented facts: every business fact on it is either from `shop.json` or a visibly labelled `[PLACEHOLDER]`, and `.studio/placeholders.md` lists them all.
5. The price list and the hours are readable at a glance on mobile (body text at least 17 px, contrast at least 4.5:1).
6. A sticky mobile Book/Call bar appears after the hero and never covers the content or the footer links.
7. The logo test passes: with the name hidden, the layout, type and colour still read as one particular shop and not as a generic barber template. Each of the mood words (sharp, warm, local) can be pointed to on the page.
8. The page is fast on a phone: no framework runtime is needed to show the content, and images are sized and lazy-loaded below the fold.

**Plus the website quality bar** (`playbooks/website/quality.md`): every rubric item scores 4 or more; slop check, screenshots at 375/768/1440, axe, and the console and links checks all pass; Lighthouse performance and accessibility are 90 or higher if it is available.

## 8. Assumptions
- It is one independent shop in one location, not a chain.
- There is one page with anchor sections (prices, hours, crew), not several pages.
- The build is static HTML/CSS with a tiny script and a build step that reads `shop.json`. You host it anywhere free (Netlify, GitHub Pages or Cloudflare Pages).
- You already use, or will use, a third-party booking app, and we link to it.
- The site is in English, and prices use a `[CURRENCY]` placeholder with no symbol assumed.
- The look is modern-classic, dark with one accent colour. Old-school or streetwear is a two-token switch.
- The voice is plain and short with a little swagger, the way a barber talks ("Walk-ins welcome. Book ahead on Saturdays.").
- There are no testimonials or review widgets until you supply real ones.
- The working title is "dry-barber", which is a project slug and not your shop's name.

## 9. Questions
1. **What is the shop called, and where is it?** Send the name, address, phone and hours, and paste your price list if you can. *Default: labelled placeholders in `shop.json` that you fill in later.*
2. **How do people book you now?** For example a Booksy, Square or Fresha link, phone only, or walk-in only. *Default: a Book button linked to a `[BOOKING URL]` placeholder that falls back to "Call to book".*
3. **Old-school or streetwear?** Think classic poles, leather and serif type, or fades, neon and heavy sans. *Default: modern-classic in the middle, dark base, one accent colour.*
