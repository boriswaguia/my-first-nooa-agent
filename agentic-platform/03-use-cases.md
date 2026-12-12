# Use cases

Agents add the most value where work has messy, unstructured input; judgment
that follows patterns but no formula; paths not known in advance; and a lot of
coordination. They add little where work is already automated, or where every
single instance needs a person to be accountable.

## DTF print shop

Direct-to-film printing: designs printed on film, then heat-pressed onto
garments. Usually small shops with high order volume. Printing is quick; the
pain is the front office: bad artwork files, back-and-forth with customers,
quotes and proofs, orders arriving on many channels.

| Use case | Type | Agent's job | Fit |
|---|---|---|---|
| Artwork intake & fixing | CMMN | Check resolution and transparency, detect thin lines, fix what's fixable, ask about the rest | ★★★★★ |
| Order intake from every channel | BPMN | Email, DMs, marketplace orders → one structured order | ★★★★★ |
| Custom B2B quotes | CMMN | Clarify needs, estimate film area, price, follow up | ★★★★ |
| Proof & approval loop | CMMN | Mockup, send, interpret feedback, revise until approved | ★★★★ |
| Misprint / complaint | CMMN | Diagnose from a photo, decide reprint or refund | ★★★★ |
| Production scheduling | BPMN | Batch by film type and deadline, flag rush orders | ★★★ |
| Gang sheet nesting | Algorithm | Solved optimization problem: use code, not an LLM | ★★ |

**Strongest case: artwork to approved job.**

```
Stage INTAKE:   extract order details · analyze each file → issues list
                sentry: issues found → enable FIX ARTWORK
Stage FIX:      discretionary: remove background · upscale · vectorize ·
                thicken lines · ask customer for a better file
                milestone: printable file
Stage PROOF:    mockup → send → interpret reply → revise
                owner steps in only after 2 unhappy rounds
                milestone: customer approved → production (BPMN)
```

## Law practice

Knowledge work, unpredictable cases, deadlines, strict confidentiality, and the
lawyer is always responsible. Legal cases are the textbook example CMMN was
designed for.

| Use case | Type | Agent's job | Fit |
|---|---|---|---|
| Litigation case management | CMMN | Track case file, deadlines and new events; propose next tasks | ★★★★★ |
| Matter intake & conflict check | BPMN | Structure the inquiry, check conflicts, prepare engagement letter | ★★★★★ |
| Document review / discovery | CMMN | Sort documents for relevance and privilege; build a timeline | ★★★★★ |
| Contract review | BPMN | Compare against the firm's playbook, suggest redlines | ★★★★ |
| Drafting first versions | Task | Letters, briefs, contracts, always reviewed by a lawyer | ★★★★ |
| Time capture & billing | BPMN | Rebuild billable time from emails and documents | ★★★★ |
| Legal research | Task | Only with verified sources: invented citations have led to sanctions | ★★★ |

**What's special about legal:** the lawyer signs everything; confidentiality and
privilege often require private model deployment; every citation must be
checked against real sources; bar rules on AI use differ by country.

## Comparison

| | DTF print shop | Law practice |
|---|---|---|
| Main pain | Messy customer input, back-and-forth | Document volume, deadlines, coordination |
| Best fit | Artwork & proof loop | Litigation case management |
| Human role | Owner handles exceptions | Lawyer decides, signs, strategizes |
| Cost of a mistake | A reprint | Malpractice, sanctions |
| Ease of starting | High: small shops, fast decisions | Low: cautious buyers, strict rules |
| Value per customer | Lower | Much higher |

DTF is the easier first prototype; law has higher value but needs more trust,
security and compliance work first.
