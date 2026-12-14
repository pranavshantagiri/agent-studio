# Person — dry-barber

Source: `.studio/prompt.md`, verbatim: "make me a site for my barber shop". That is everything we have.
Anything below that goes beyond those eight words is an **inference** and is marked that way.

## Who is asking
- The owner of a barber shop, or someone who runs it ("**my** barber shop"). They own it or feel like they do.
- Situation (inference): a small, local, probably independent shop. The request is short and casual,
  so they are likely busy, not technical, and want it handled without a long process.
- What they're trying to get done (inference): get more people through the door and fill the chair,
  and look legit when someone searches for them or taps the link in their Instagram/Google profile.
- Not known: shop name, location, number of barbers, prices, whether they already take online bookings.

## Who it's for
- Local people looking for a haircut, mostly on a phone, often searching "barber near me".
  In about 10 seconds they need to know: **where is it, when is it open, what does it cost, how do I book/call.**
- Regulars who want the hours or a booking link quickly.
- What they should feel: "this place is good, it's my kind of place, I'll go." Trust and a bit of personality.
- What they should do: book, call, or get directions. Everything else comes second.

## What they care about (inference: no rants given, so these are read from the context)
- **Being found and booked.** A site that looks nice but has no clear "Book / Call / Directions" fails them.
- **It looks like *their* shop**, not a franchise. Barbering is about identity and culture.
  The shop's own look (chair, poles, neon, fades, the crew) matters more than stock photos.
- **Low effort to keep up to date.** They are not going to maintain a CMS. Hours and prices must be easy to change.
- **Fast on a phone.** Customers are standing on a street or scrolling in bed.

## What would disappoint them
- A generic "AI template" site: a stock photo of a bearded guy with scissors, "Elevate your grooming experience", beige.
  It would look like every other barber chain site and say nothing about their shop.
- Made-up facts (fake address, fake reviews, fake prices) that they then have to hunt down and fix.
- Something they can't update or that breaks when they try to.
- Booking buried below the fold or missing.

## Voice
- Plain, short, confident, a little bit of swagger. Sounds like the barber talking, not a marketing agency.
  "Walk-ins welcome. Book ahead on Saturdays." Not "We curate bespoke grooming experiences."
- No jargon and no fluff. Prices are written out clearly.
- Mood words: **sharp, warm, local**.

## Unknowns that matter (max 3, each with a default)
1. **Shop identity (name, address, hours, prices, photos).** Default: clearly marked placeholders in a single
   `content` file (e.g. `[SHOP NAME]`, `[ADDRESS]`) so nothing is invented and the owner fills in one place.
   Why: inventing facts about a real business is the worst failure here.
2. **Booking method.** Default: a large "Book" button linking out to a configurable URL (Booksy/Square/Fresha-style)
   plus tap-to-call and a map link. Why: most small shops already use a booking app. Building our own is out of scope.
3. **Vibe: classic/old-school or modern/streetwear.** Default: a bold, modern-classic look (strong type, dark plus
   one accent colour, real-photo slots) that the theme can push either way with a couple of tokens. Why: it sits
   between both and avoids the beige-template look. If they answer one kickoff question, it should be this one.
