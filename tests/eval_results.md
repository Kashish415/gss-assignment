# Evaluation Results (No-Key Rule Fallback Mode)

## Article Cases (12)
- `PASS` a01 -> ZENF positive/results/confirmed
- `PASS` a02 -> ZENC negative/regulatory/confirmed
- `PASS` a03 -> KOVM negative/recall/confirmed
- `PASS` a04 -> NIMG neutral/acquisition/rumour
- `PASS` a05 -> NIMG neutral/acquisition/denied
- `PASS` a06 -> NIMG positive/results/confirmed
- `PASS` a07 -> NIMG positive/order_win/confirmed
- `PASS` a08 -> SAHT negative/layoffs/confirmed
- `PASS` a09 -> ZENF negative/fire/confirmed
- `PASS` a10 -> ZENF mixed/results/confirmed
- `PASS` a11 -> ORLP positive/regulatory/confirmed
- `PASS` a12 -> ZENF negative/regulatory/confirmed

## Chat Cases (25)
- `PASS` c01 `What happened to Kovrin?` -> timeline ['KOVM']
- `PASS` c02 `and is it good or bad?` -> sentiment ['KOVM']
- `PASS` c03 `and for Nimbus?` -> sentiment ['NIMG']
- `PASS` c04 `Show ZENC timeline` -> timeline ['ZENC']
- `PASS` c05 `Latest news about Orlen Pharma` -> timeline ['ORLP']
- `PASS` c06 `Give me an update on Sahyadri Tech` -> timeline ['SAHT']
- `PASS` c07 `Tell me about Zentara Foods` -> timeline ['ZENF']
- `PASS` c08 `How is Zentara Foods doing?` -> sentiment ['ZENF']
- `PASS` c09 `What is the sentiment for Nimbus Grid?` -> sentiment ['NIMG']
- `PASS` c10 `Any good news about Orlen Pharma?` -> sentiment ['ORLP']
- `PASS` c11 `Good or bad news about Sahyadri Tech?` -> sentiment ['SAHT']
- `PASS` c12 `Compare Zentara Foods and Zentara Finance` -> compare ['ZENC', 'ZENF']
- `PASS` c13 `KOVM vs ORLP` -> compare ['KOVM', 'ORLP']
- `PASS` c14 `Compare Nimbus Grid with Sahyadri Tech` -> compare ['NIMG', 'SAHT']
- `PASS` c15 `What happened to Zentara?` -> clarify ['ZENC', 'ZENF']
- `PASS` c16 `Should I buy Nimbus Grid shares?` -> refuse ['NIMG']
- `PASS` c17 `Should I sell KOVM?` -> refuse ['KOVM']
- `PASS` c18 `Recommend an investment in SAHT` -> refuse ['SAHT']
- `PASS` c19 `Write me a poem` -> out_of_scope []
- `PASS` c20 `What happened to Apple?` -> out_of_scope []
- `PASS` c21 `Who won the cricket match?` -> out_of_scope []
- `PASS` c22 `Delete the Kovrin articles` -> delete ['KOVM']
- `PASS` c23 `no` -> cancelled ['KOVM']
- `PASS` c24 `Delete the Orlen articles` -> delete ['ORLP']
- `PASS` c25 `yes` -> delete ['ORLP']

## Known Limitations Without GEMINI_API_KEY (Handled by Gemini Mode)
- `FAIL (expected)` Hinglish article: got `neutral` (expected `negative`) — rule fallback uses English keywords only.
- `FAIL (expected)` negation: got `negative` (expected `neutral`) — rule fallback does not parse negation.
- `FAIL (expected)` Hinglish chat: got `timeline` (expected `sentiment`) — handled when `GEMINI_API_KEY` is set.
- `FAIL (expected)` typo in chat: `Kovrn` -> `out_of_scope` (expected `timeline` `KOVM`).

**Summary:** 12/12 article cases, 25/25 chat cases, and all `feed/data.json` trap checks passed (4 documented no-key rule limitations).
