# Crumblebake roadmap

Ideas parked until the app is live and real bakers are using it (written Dec 17, 2026, while 1.0 was in App Review).
Decide what to build next from what those bakers ask for, and from two numbers in PostHog/RevenueCat:
how many new bakers send a deposit request in their first week, and how many keep paying after the trial and first month.

## Right after approval

- Point the website's "Coming soon to the App Store" buttons (home page and pricing calculator) at the App Store link.
- Add Apple's Smart App Banner to crumblebake.com.
- Change the TikTok/Instagram bio link to the App Store and post the two download carousels (design/social, posts 01 and 03).
- Ask early users for a line of feedback and permission to share it (testimonials and baker spotlights). Never invent quotes.

## Build 9 candidates

- **"Sent with Crumblebake" footer** on quotes, invoices, receipts and payment-request messages, removable in Settings.
  Free reach: every baker's customers see it.
- **DM to order, no AI**
  1. Share a DM screenshot or text to Crumblebake (share extension), or paste it in New Order.
  2. The original message stays pinned above the order form; tap a phrase to drop it into a field.
  3. Pre-fill what's clear, all on the phone: Apple's text recognition (Vision / Live Text) for screenshots,
     NSDataDetector for dates, times, phones, addresses and amounts, matching against the baker's own products and
     flavors, keyword lists for allergens, patterns for quantities ("2 dozen", "8 inch", "serves 20").
  4. Always a draft the baker confirms.
  No new privacy disclosures, since nothing leaves the phone.
- **Order template message** bakers can send customers ("Name / Date / Pickup or delivery / Bake and size / Flavor / Allergens").
- Privacy manifest already updated (User ID for analytics, Contacts) and ships with the next build.

## Later: AI for messy messages

Only if bakers say the no-AI draft misses too much. Options: Apple's on-device model on newer iPhones (free, private),
or a Supabase edge function calling a vision model (works everywhere, small cost per message).
The server route needs a privacy policy and App Privacy update before shipping.

## Web (one product, two surfaces)

The phone is for capture and quick actions in the kitchen; the web is for desk work. Same Supabase data, no second backend.

1. **Customer order-request form** (crumblebake.com/<bakery>): customers enter date, bake, flavor and allergens;
   it lands in the app as an inquiry. "Powered by Crumblebake" brings in new bakers. The first web piece to build.
2. **Web dashboard**: orders, calendar, money owed, printing (packing lists, labels, weekly bake schedule, invoices).
3. **Desk features**: spreadsheet import, bulk price edits, monthly/yearly income and tax exports, expenses.
4. **Team**: a helper's own login. **Integrations**: Google Calendar sync, Stripe card payments, email confirmations.

Open questions before any web editing:
- Sign-in: app accounts start anonymous; bakers would link Sign in with Apple (works on the web) or add email sign-in.
- Subscriptions: RevenueCat web billing (Stripe) can unlock app and web together, and covers Android users.
  Check Apple's current rules before linking to outside payment from inside the app.
- Sync: the app is local-first with background sync. Confirm edits made on the web merge cleanly into the phone's copy.

## Marketing

- Free pricing calculator: crumblebake.com/pricing-calculator (submitted to Google Search Console).
- Social carousels: design/social (make.py + posts.json). TikTok slides keep to TikTok's safe zone
  (top 240, bottom 660, 120 each side, button column right from y 840) and are checked automatically.
  Mix: about one download ad, one calculator post and one fun/no-ask post a week.
- Apple Search Ads from launch day (cake pricing, bakery order app, home bakery, cake calculator, competitor names), ~$10–20/day.
- Small creator deals (home bakers with 5k–50k followers) once ads are running; Meta ads only after a hook is proven.
