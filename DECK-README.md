# DECK-README: mockcheck presentation kit (updated 2026-12-13)

Pages (all static, on https://mockcheck.pages.dev): `/pitch.html` (7 slides, 60 s), `/present.html` (one scroll, 120 s), `/deck.html` (story deck, 18 slides incl. 2 backups, anchors #s1..#s18), dashboard `/`. Regenerate: `python scripts/build_kit.py`, deploy `bash scripts/deploy_site.sh`.

**Primary audience (assumed, Amit to confirm):** a biosecurity evaluation lead deciding which sequence models to trust. Other audiences (scientist, funder) not yet built.

**Throughline (one sentence):** a sequence model's score means nothing until you know how far the test is from the training data and what a counting baseline scores.

**Sections and minutes (15-min talk):** fire and thanks s1-s2 (1) · who s3 (1) · why s4-s6 (3) · how s7-s9 (4) · what s10-s14 (5) · next and ask s15-s16 (1). **5-min cut:** s1, s4, s5, s8, s11, s12, s16. **Backups:** s17 agent traces, s18 label definitions.

**Three numbers:** 0.99 (3-mer on sealed split) vs 0.96 (fine-tuned model); 29-48% of "held-out" rows >= 0.9 similar to training; region ~0 utility for every method.

**Likely questions -> slide:** are labels ground truth? s7 (no: internal consistency, external audit not done) · does the eval-tied loss help? s10 (not proven) · why not a bigger model? s15 (next) · how do agents behave? s17.

**Gaps (honest):** thanks, funders and mentors "not stated in the project record"; no screenshots/recordings yet; the 3D hero is a CSS stand-in because Blender waits for the resource guard to read OK (recipe: `C:\Temp\zikelato-bench\render\gelato_kit.py`).
