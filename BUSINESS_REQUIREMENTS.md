# Tideglass House · Stage 0 business brief

Tideglass House is a fictional, family-run coastal venue in California. Its owner needs help answering common questions, catching missing details and producing consistent event estimates. The customer can explore menus anonymously. The owner receives a structured inquiry only after the customer agrees to follow-up.

**Start with one example.** A couple asks for a beach wedding for 100 with the most expensive menu. The highest standard estimate is **$50,000** before tax and gratuity. Change the headcount to 90 and the same event costs $47,000. The venue and beach setup stay fixed.

## 1. What is real and what is simulated

- **Your requirements** define the two event types, the paid beach setup and optional property tent, the indoor social limit, cheaper social events, optional courses, mutually exclusive dinners and the $50,000 reference.
- **The six supplied PDFs** provide menu names and inspiration for short descriptions. [The catalog](data/catalog.json) records the source filename and page for each choice. Five selections come from each document. Buffet names represent complete menus. Plated names represent the featured entrée. Names use normalized capitalization and spacing.
- **Fictional assumptions** include the brand, all prices, inclusions, service limits, location, timing and follow-up policies. No source pricing, guest minimum, contact information or supplier terms govern the simulation. This project has no real client, transactions, availability feed or measured outcomes.

| Change this file | To change |
|---|---|
| [catalog.json](data/catalog.json) | Menu names, IDs, course assignments, vegan tags and base prices in cents |
| [rules.json](data/rules.json) | Venue charges, event pricing, limits, clock, consent and retention |
| [company](data/knowledge/company.md), [venues](data/knowledge/venues.md), [menus](data/knowledge/menus.md), [policies](data/knowledge/policies.md), [FAQ](data/knowledge/faq.md) | Customer-facing knowledge for retrieval |
| [scenarios.jsonl](data/scenarios.jsonl) | Twelve synthetic conversations and expected outcomes for development |

Keep the same version in both JSON files. For price changes publish a new version and update the matching reference examples. Only the five knowledge documents are intended for semantic retrieval. Read amounts and numeric limits from structured data. Keep the PDFs, this brief and evaluation answers out of the retrieval index.

## 2. Event options

| Event | Fixed charge | Menu pricing | Space rule |
|---|---:|---:|---|
| Property wedding | $15,000 | Full rate | Ask about a large tent. Add $3,500 only for yes |
| Beach wedding | $20,000 | Full rate | $15,000 base plus $5,000 beach setup. No property tent |
| Indoor social | $2,500 | 60% of full rate | Up to and including 75 guests |
| Outdoor social | $2,500 | 60% of full rate | Required above 75 guests |

A birthday, anniversary, reunion or company party is a social gathering. Standard staffing and setup on the property are included. The lighter social service has its own rate. The customer cannot negotiate that rate in chat. No travel zones, delivery, extra service fee or additional staffing calculator.

For a 76-person indoor social request, explain the limit and ask whether outdoors works. Wait for confirmation before changing the venue. If the customer insists on indoors, explain that it is unavailable for that group size and offer owner help with alternatives. Never quote the invalid layout.

### Menu choices

Each selection covers the entire group. All courses are optional. Each group shares a single menu to avoid tracking individual plates. A venue-only event is valid. Standard cocktails are priced as event service per attendee, with no individual drink counts or open bar.

| Course | Selection | Full rate per guest, before the social adjustment |
|---|---|---|
| Passed hors d’oeuvres | Choose zero to three distinct items | H1 $8 · H2 $10 · H3 $12 · H4 $15 · H5 $18 |
| Buffet | Choose one buffet, one plated dinner or neither | B1 $60 · B2 $70 · B3 $80 · B4 $90 · B5 $110 |
| Plated | Shares the dinner slot with buffet | P1 $100 · P2 $125 · P3 $140 · P4 $160 · P5 $185 |
| Dessert | Zero or one | D1 $12 · D2 $15 · D3 $17 · D4 $20 · D5 $25 |
| Signature cocktail | Zero or one | C1 $20 · C2 $25 · C3 $30 · C4 $35 · C5 $45 |
| Vegan alternatives | Fill the corresponding course slots | V1 or V2 passed $8 or $10 · V3 buffet $65 · V4 plated $95 · V5 dessert $10 |

For an all-vegan meal, suggest the vegan-tagged food choices. Other dishes have no verified vegan tag. Ask about conflicting choices. No drink is certified vegan in this catalog. Refer strict ingredient questions, allergy guarantees and mixed menus to the owner. For an undecided customer, suggest up to two options that meet their preferences and explain the differences. Do not choose a paid item silently.

### Price contract

1. Validate the event and venue first. Use exactly one event base. Add applicable beach setup or the confirmed property tent once.
2. Look up every selected ID in the active catalog. Reject unknown, repeated or incompatible items. For each item multiply its wedding unit cents by the event's menu percentage, divide by 100 and round half up to a whole cent. The current menu divides exactly.
3. Multiply each adjusted unit rate by the guest count. Add those lines to the fixed charges. Skipped courses cost zero. No extra percentage, automatic discount or tax calculation.
4. Show the charge names, quantities, rates, total USD, exclusions, version and expiry. These are estimates only. Recheck any changed details before saving.

#### Most expensive beach wedding for 100

| Line | Calculation | Amount |
|---|---:|---:|
| Wedding base | Fixed | $15,000 |
| Beach setup | Fixed | $5,000 |
| Fig Wrapped in Prosciutto, Grilled Shrimp on Lemon Grass Skewers and Traditional Mini Crab Cakes | 100 × ($12 + $15 + $18) | $4,500 |
| Seared Filet Mignon with Cabernet Reduction | 100 × $185 | $18,500 |
| Individual Warm Chocolate Cakes | 100 × $25 | $2,500 |
| Guava Chili Margarita | 100 × $45 | $4,500 |
| **Total** | **$20,000 + 100 × $300** | **$50,000** |

The three highest passed rates together are $45. No vegan substitute or buffet exceeds its corresponding maximum. The same menu for 100 people costs $45,000 on the property, $48,500 with the tent or **$20,500** for an outdoor social.

#### Other reference estimates

| Scenario | Independent calculation | Expected |
|---|---|---:|
| 80-person tented wedding, Santa Maria BBQ only | $15,000 + $3,500 + 80 × $80 | $24,900 |
| Same event corrected to 90 guests | $18,500 + 90 × $80 | $25,700 |
| 75 indoors, social, Cantina Soft Tacos only | $2,500 + 75 × $36 | $5,200 |
| 76 indoors, same selection | Block until outdoor space is confirmed | No estimate |
| 76 outdoors, same selection | $2,500 + 76 × $36 | $5,236 |
| 50 outdoors, vegan social, V1, V3 and V5 | $2,500 + 50 × ($4.80 + $39 + $6) | $4,990 |
| 40 indoors, social with H1 and H2 only | $2,500 + 40 × ($4.80 + $6) | $2,932 |
| Property wedding with no tent or menu | $15,000 base | $15,000 |

## 3. Workflows and definitions of done

| Request | Required input | Expected behavior |
|---|---|---|
| Question | Topic only | Cite an approved section or acknowledge a gap. No form |
| Recommendation | Available preferences and event facts | Offer eligible choices, clarify missing constraints and wait for selection |
| Estimate | Event type, date, local start time, guest count, venue, tent if applicable, course decisions and dietary preference | Ask one or two focused questions at a time. Return a complete, anonymous estimate |
| Correction | Changed facts | Preserve unrelated facts, invalidate the old estimate, recheck venue and recalculate |
| Qualified lead | Confirmed current estimate, explicit consent, name and email | Save one event, quote and consent receipt. Return the same receipt for retries |
| Owner review | Reason, available event facts, explicit consent, name and email | Save one pending review, no automatic quote. The owner can mark it handled |

**Representing a draft.** Use the event keys in [rules.json](data/rules.json). A missing key means unanswered. Use an empty list for skipped passed bites and the string `none` for a skipped dinner, dessert, cocktail or no dietary needs. A named dinner ID determines its style. A style alone still needs a selection. “Only” or “venue only” can explicitly decline other courses. For a property wedding require a boolean `tent`. Remove it when the venue changes. Reject a request for a beach tent and explain the options.

**Defaults for the demo.** Use local California calendar dates and positive whole guest counts. Clarify past dates, vague dates, ranges or zero guests. Events with under seven days’ notice or over 150 guests go to review. Exactly seven days and 150 guests qualify if other rules pass. Estimates last seven calendar days or until event start, whichever comes first. An expired or edited estimate requires reconfirmation. Only the owner can confirm availability, changes to a booked event or refunds.

**Privacy.** Use fictional information only. Explain temporary draft storage before chat. Keep anonymous drafts for 24 hours and demo owner records for seven days. Never request contact in chat. Use the separate, unchecked opt-in from the rules file. Declining creates no lead or review. Offer help without promising a callback. Do not collect medical details.

**Scenario format.** Each line contains a fixed local date, version, customer turns and an answer key. Source IDs use the Markdown file stem and heading slug. Multiple sources are acceptable alternatives. Line amounts and totals are cents. A null total means no quote. Turn totals track the current valid draft even during a question. Owner rows count saved inquiries. These examples contain no consented submissions. Add those integration cases in Stage 6. Keep these visible cases in development when splitting the eventual evaluation set.

## 4. Success measures and limits of inference

The owner wants fewer repeated questions, complete event briefs, consistent prices and organized follow-up. Proposed targets for the future simulation are exact line items on every required estimate, zero prohibited quotes or unauthorized writes, and at least 90% supported answers and task completion. Report counts, misses and denominators. Compare correct required fields and operator minutes with manual preparation in [Stage 11](PROJECT_PLAN.md#stage-11). Treat monthly savings as projections. No application or business performance has been measured.
