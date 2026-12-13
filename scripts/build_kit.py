#!/usr/bin/env python3
"""Builds docs/pitch.html, docs/present.html, docs/deck.html (static, dark, one message per slide).
Every number below is copied from a committed result table or STATE.md; source named in SRC.
Run: python scripts/build_kit.py  (then bash scripts/deploy_site.sh)."""
import os, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPDATED = "2026-12-13"
LIVE = "https://mockcheck.pages.dev"


FACTS = {
 "dist": ("Distance = 5-mer Jaccard similarity, not Hamming",
  "For each test protein we list every run of 5 amino acids in it (a 5-mer), do the same for each training protein of the same virus, and score the overlap: shared 5-mers divided by all distinct 5-mers in either (the Jaccard index, 1 = identical sets, 0 = nothing shared). The test sequence's similarity is its best score against any training sequence. We use 'similarity', so far = low. A Hamming distance counts position-by-position mismatches and needs the two sequences aligned and equal length; 5-mer sets need no alignment and cope with insertions, deletions and different lengths. Rough scale from our own build script: 0.7 is about 96% identity (approximate, not an alignment).",
  "Tiers: seen = the sequence is in the training set (a memorisation reference, not a held-out test); near = similarity >= 0.9; mid = 0.7 to < 0.9; far = < 0.7.",
  "scripts/p4_build_groundtruth.py (kmers(), nn_sim_train); tier cut-offs in scripts/p4_analyze.py tier_of() line 57. Literature pointers (not re-read this session): Jaccard 1901, Bull. Soc. Vaudoise Sci. Nat. 37:547; Ondov et al. 2016 Mash, Genome Biology 17:132 (k-mer Jaccard as a sequence distance)."),
 "knn": ("Nearest-neighbour utility by distance tier",
  "Utility per sequence: +1 if the predicted host and region are right, -1 if wrong, 0 if the model abstains, averaged over the host and region heads. Nearest-neighbour copies the labels of the most similar training sequence (abstains if too dissimilar).",
  "n = 1,003 seen, 91 near, 180 mid, 352 far sequences (blind split included). 1 run: this rule is deterministic, so there is no seed variation. Error bars: 95% bootstrap over sequences, 500 resamples: seen 0.86 [0.83, 0.88], near 0.63 [0.52, 0.73], mid 0.58 [0.51, 0.67], far 0.31 [0.26, 0.37]. Caveat: resampling sequences ignores that related sequences cluster, so these intervals are probably too narrow. The fall from near to mid is within noise; the fall to far is not.",
  "results/p4_tiered.tsv (rows knn+abstain), written by scripts/p4_analyze.py tiered(); rule in scripts/p4_baselines.py. Utility with an abstain option: Geifman and El-Yaniv 2017, NeurIPS, 'Selective classification for deep neural networks' (pointer, not re-read this session)."),
 "ft": ("Fine-tuned model by tier (not monotone)",
  "Fine-tuned ESM-2 35M, cross-entropy, 3x steps and 5x encoder rate, with an abstain threshold set on the dev split.",
  "3 seeds (0,1,2), same n per tier. Utility: seen 0.82 [0.81, 0.84], near 0.58 [0.50, 0.66], mid 0.44 [0.37, 0.51], far 0.55 [0.51, 0.59]. Mid is lower than far, so 'accuracy melts with distance' is true of nearest-neighbour, not of this model. Bootstrap over sequences, 500 resamples (same caveat).",
  "results/p4_tiered.tsv (ce_long+abstain); scripts/p4_train.py. ESM-2: Lin et al. 2023, Science 379:1123 (pointer, not re-read this session)."),
 "blind": ("0.99 vs 0.96 on the sealed blind split",
  "Host-class accuracy: a logistic regression on counts of 3-letter words (3-mers) vs the fine-tuned ESM-2 35M. The blind split holds whole sequence clusters out, sealed before any model was chosen; it is the one clean novelty split.",
  "Blind split = 261 sequences (207 with an independently evidenced host label). Fine-tuned model: 3 seeds; the 3-mer rule is deterministic. Error bars are in the audit file; no choice was based on this split. A 0.03 gap on 207 labels is not large; the robust statement is that the model does not beat the baseline.",
  "results/p4_eval_suite.json (built by scripts/p4_eval_suite.py). Shortcut-baseline logic: Geirhos et al. 2020, Nature Machine Intelligence 2:665 'Shortcut learning in deep neural networks' (pointer, not re-read this session)."),
 "cv": ("3-mer vs ESM-2 on unseen clusters",
  "Out-of-fold host (and region) accuracy when whole similarity clusters are held out: 5 folds, clusters never split across folds.",
  "5 seeds (different cluster-to-fold assignments). Host: 3-mer 0.897 vs ESM-2 35M 0.84; region 0.597 vs 0.51. Host gap -0.05 with a bootstrap interval excluding 0; region gap -0.09 is borderline. One small encoder only; a bigger one is untested.",
  "results/zoo/baseline_3mer.json (scripts/p4_zoo_eval.py) and results/p4_robust/ (scripts/p4_robust.py)."),
 "sim90": ("29-48% of 'held-out' rows are >= 0.9 similar to training",
  "Share of rows in test_geo, test_time and test_host whose nearest training sequence has 5-mer Jaccard similarity >= 0.9 (near-copies). The split names (new country, new year, new host) said hard; the sequences said easy.",
  "Counted per split on all rows (test_geo 355, test_time 497, test_host 44 rows). Also 18 exact copies of training sequences. A count, so no error bar. Only dev and blind (whole clusters held out) have 0 or few near-copies.",
  "results/p4_eval_suite.json (S1_integrity); scripts/p4_eval_suite.py."),
}

def F(key, shown):
    t, what, how, prov = FACTS[key]
    return (f'<details class="f"><summary>{shown}</summary><div class="pop"><b>{html.escape(t)}</b>'
            f'<p><u>What it is</u> {html.escape(what)}</p><p><u>How measured</u> {html.escape(how)}</p>'
            f'<p><u>Provenance</u> <code>{html.escape(prov)}</code></p></div></details>')

def Q(*pairs):
    li = "".join(f"<li><b>{html.escape(q)}</b> {html.escape(a)}</li>" for q, a in pairs)
    return f'<details class="qs"><summary>likely questions</summary><ul>{li}</ul></details>'

Q_DIST = Q(("What distance, Hamming?", "No: 5-mer Jaccard similarity to the nearest training sequence; no alignment needed."),
           ("How many runs?", "Nearest-neighbour is deterministic (1 run); the fine-tuned model has 3 seeds."),
           ("Error bar?", "95% bootstrap over sequences, 500 resamples; probably too narrow because related sequences cluster."),
           ("Is 'seen' a test?", "No, it is the training set, shown as the memorisation ceiling."))

def bars(rows):
    out = ['<div class="bars">']
    for row in rows:
        label, val, mx, cls = row[:4]; key = row[4] if len(row) > 4 else None
        w = max(0, min(100, 100 * val / mx))
        shown = F(key, f"{val:.2f}") if key else f"{val:.2f}"
        out.append(f'<div class="bar {cls}"><span>{html.escape(label)}</span><span class="t"><i style="--w:{w:.0f}%"></i></span><b>{shown}</b></div>')
    out.append('</div>')
    return "".join(out)

def page(title, nav, body, snap=True):
    links = "".join(f'<a href="{h}"{" class=on" if h == nav else ""}>{t}</a>' for h, t in
                    [("pitch.html", "pitch"), ("present.html", "one-slider"), ("deck.html", "deck"), ("changelog.html", "changelog"), ("index.html", "dashboard")])
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><link rel="stylesheet" href="kit.css"></head><body class="{'snap' if snap else ''}">
<nav class="top">{links}</nav>{body}
<div class="foot">mockcheck · updated {UPDATED} · <a href="{LIVE}" style="pointer-events:auto">{LIVE.replace("https://", "")}</a></div>
<script src="kit.js"></script></body></html>'''

def S(inner, id_=None, n=None):
    a = f' id="{id_}"' if id_ else ""
    num = f'<span class="num">{n}</span>' if n else ""
    return f'<section class="slide"{a}>{num}<div class="in">{inner}</div></section>'

def R(x): return f'<div class="reveal">{x}</div>'

# ---------- pitch (60 s, 7 slides) ----------
p = [
 S(R('<div class="slabs"><i></i><i></i><i></i><i></i></div>') + R('<h1>A model scores <span class="acc">'+F("blind","0.96")+'</span>.<br>Counting 3-letter words scores <span class="acc">'+F("blind","0.99")+'</span>.</h1>') + R('<p class="sub">Host prediction on a sealed set of viral sequences.</p>')),
 S(R('<h2>Biosecurity teams are asked to trust sequence models for where a virus came from and what it infects.</h2>') + R('<p class="sub">Most evaluations cannot tell skill from memorising near-copies.</p>')),
 S(R('<div class="big">'+F("sim90","29–48%")+'</div>') + R('<p class="sub">of "held-out" rows are at least 90% similar to training sequences. The split name said hard. The data said easy.</p>')),
 S(R('<h2>mockcheck</h2>') + R('<p class="sub">Curated, independently evidenced labels. Difficulty by distance to training data. Honest baselines.</p>') + R('<div class="row"><span class="chip">3,177 sequences</span><span class="chip">1,648 doubly-evidenced</span><span class="chip">sealed blind split</span></div>')),
 S(R('<h2>What it shows</h2>') + R(bars([("3-mer baseline", .897, 1, "hi", "cv"), ("ESM-2 35M fine-tuned", .84, 1, "", "cv")])) + R('<p class="sub">Host accuracy on unseen sequence clusters (5 seeds). Region: 0.60 vs 0.51.</p>')),
 S(R('<h2>Why now</h2>') + R('<p class="sub">Protein and DNA language models are being bought and screened for biosecurity today. Nobody can tell the buyer which score means anything.</p>')),
 S(R('<h2>The ask</h2>') + R('<p class="sub">Run your model on our sealed split, or give us a labelled set with a holdout you trust.</p>') + R(f'<p><a href="{LIVE}">{LIVE.replace("https://", "")}</a></p>')),
]
open(os.path.join(ROOT, "docs/pitch.html"), "w", encoding="utf-8", newline="\n").write(
    page("mockcheck pitch", "pitch.html", "".join(p)))

# ---------- one-slider (120 s, one continuous scroll) ----------
one = f'''<section class="slide" style="min-height:auto"><div class="in" data-view>
{R('<div class="slabs"><i></i><i></i><i></i><i></i></div>')}
{R('<h1>Does your model know, or does it remember?</h1>')}
{R('<p class="sub">A language model says "swine, North America". A word-count baseline says the same. Which one do you trust?</p>')}
</div></section>
<section class="slide" style="min-height:auto"><div class="in" data-view>
{R('<h2>The problem</h2>')}
{R('<div class="big">18 / 72</div>')}
{R('<p class="sub">Agent runs that got the answer right in our first round, identical failures across models: the gold answer itself contradicted the prompt. Evaluations fail quietly.</p>')}
</div></section>
<section class="slide" style="min-height:auto"><div class="in" data-view>
{R('<h2>What we built</h2>')}
{R('<div class="row"><div class="card"><div class="n">3,177</div><p>influenza A, rabies, rotavirus A sequences with host and region</p></div><div class="card"><div class="n">1,648</div><p>with both labels backed by a second, independent field</p></div><div class="card"><div class="n">4</div><p>distance tiers: seen, near, mid, far from training</p></div></div>')}
</div></section>
<section class="slide" style="min-height:auto"><div class="in" data-view>
{R('<h2>Nearest-neighbour utility falls as sequences get further from training</h2>')}
{R(bars([("seen", .86, 1, "gd", "knn"), ("near", .63, 1, "", "knn"), ("mid", .58, 1, "", "knn"), ("far", .31, 1, "lo", "knn")]))}
{R('<p class="sub">Distance = '+F("dist","5-mer Jaccard similarity")+' to the closest training sequence. The fine-tuned model is not monotone: '+F("ft","0.55 far")+'.</p>'+Q_DIST)}
</div></section>
<section class="slide" style="min-height:auto"><div class="in" data-view>
{R('<h2>Break it on purpose</h2>')}
{R(bars([("clean", .91, 1, "gd"), ("5% mutated", .84, 1, ""), ("20% mutated", .60, 1, ""), ("half truncated", .68, 1, ""), ("shuffled", .37, 1, "lo")]))}
{R('<p class="sub">Host accuracy of the fine-tuned model under perturbation. Shuffled-label control: 0.19.</p>')}
</div></section>
<section class="slide" style="min-height:auto"><div class="in" data-view>
{R('<h2>Contributions</h2>')}
{R('<div class="row"><span class="chip">label evidence tiers</span><span class="chip">distance-tier scoring</span><span class="chip">eval-tied loss</span><span class="chip">shortcut baselines</span><span class="chip">agent trace harness</span></div>')}
{R('<p class="sub">Region from one protein: about 0 for every method. Host is learnable. We say so.</p>')}
</div></section>
<section class="slide" style="min-height:auto"><div class="in" data-view>
{R('<h2>The ask</h2>')}
{R('<p class="sub">Bring a model and a holdout you trust. We score it the same way.</p>')}
{R(f'<p><a href="{LIVE}">{LIVE.replace("https://", "")}</a></p>')}
</div></section>'''
open(os.path.join(ROOT, "docs/present.html"), "w", encoding="utf-8", newline="\n").write(
    page("mockcheck one-slider", "present.html", one, snap=False))

# ---------- story deck (who, why, how, what) ----------
d = []
def add(inner, anchor=None):
    d.append((inner, anchor))
add('<h1>Does a biosecurity sequence model know, or remember?</h1><p class="sub">mockcheck story deck · primary audience: a biosecurity evaluation lead (assumed; Amit to confirm)</p>')
add('<h2>Thanks</h2><p class="sub">Mentors and collaborators: not stated in the project record. Add before presenting.</p>')
add('<h2>Who</h2><div class="row"><div class="card"><div class="n">Buyers</div><p>Teams screening protein and DNA models for biosecurity</p></div><div class="card"><div class="n">Funders</div><p>not stated in the project record</p></div><div class="card"><div class="n">Competitors</div><p>public evals and company benchmarks, surveyed on the dashboard (Phase 3)</p></div></div>', "who")
add('<h2>Why: the fire</h2><div class="big">'+F("blind","0.99")+'</div><p class="sub">A 3-mer logistic regression on the sealed split. The fine-tuned model scores '+F("blind","0.96")+'.</p>', "why")
add('<h2>Why not just trust the split names?</h2><div class="big">'+F("sim90","29–48%")+'</div><p class="sub">of test_geo, test_time and test_host rows are ≥ 0.9 similar to training. Only the blind split is a clean novelty test.</p>')
add('<h2>Reasons not to do this</h2><p class="sub">One small encoder, three to five seeds, labels checked for internal consistency only. Region may be unlearnable from one protein. Say so first.</p>')
add('<h2>How: labels</h2><div class="row"><div class="card"><div class="n">A</div><p>independent field (strain name) agrees with submitter field</p></div><div class="card"><div class="n">B</div><p>no independent evidence</p></div><div class="card"><div class="n">X</div><p>conflict: label blanked</p></div></div><p class="sub">Tier A is internal consistency, not external truth.</p>', "how")
add('<h2>How: splits by distance</h2>' + bars([("seen", .86, 1, "gd", "knn"), ("near", .63, 1, "", "knn"), ("mid", .58, 1, "", "knn"), ("far", .31, 1, "lo", "knn")]) + '<p class="sub">Distance = ' + F("dist", "5-mer Jaccard similarity") + ' to the nearest training sequence. Nearest-neighbour baseline; the fine-tuned model is ' + F("ft", "not monotone") + '.</p>' + Q_DIST)
add('<h2>How: a loss equal to the eval</h2><p class="sub">Utility: +1 right, −1 wrong, 0 abstain. Expected utility from the softmax, exact. From scratch it collapses; after a warm start it matches cross-entropy.</p>')
add('<h2>What: training longer wins</h2>' + bars([("cross-entropy, 200 steps", .27, 1, ""), ("cross-entropy, 3x + 5x lr", .35, 1, "hi"), ("warm-start utility, worst-stratum", .40, 1, "hi")]) + '<p class="sub">Held-out utility. Intervals overlap: no proven edge for the eval-tied loss.</p>', "what")
add('<h2>What: one stratum alone hurts</h2>' + bars([("own stratum, trained on it", .57, 1, ""), ("own stratum, average model", .67, 1, "hi"), ("other strata, trained on one", .00, 1, "lo")]) + '<p class="sub">Host-only held-out utility.</p>')
add('<h2>What: host yes, region no</h2>' + bars([("host 3-mer", .897, 1, "hi", "cv"), ("host ESM-2 35M", .84, 1, "", "cv"), ("region 3-mer", .597, 1, "hi", "cv"), ("region ESM-2 35M", .51, 1, "", "cv")]) + '<p class="sub">Cluster-held-out folds, 5 seeds.</p>')
add('<h2>What: break it on purpose</h2>' + bars([("clean", .91, 1, "gd"), ("5% mutated", .84, 1, ""), ("20% mutated", .60, 1, ""), ("trunc 50%", .68, 1, ""), ("shuffled", .37, 1, "lo"), ("shuffled labels", .19, 1, "lo")]))
add('<h2>What: Phase 5, Cas13a</h2><p class="sub">Escape flag AUROC 0.87 vs mismatch count 0.84 vs guide-only 0.60; at 90% recall precision is about 0.30, and a fixed threshold fails under shift.</p>')
add('<h2>Next</h2><div class="row"><span class="chip">larger ESM-2</span><span class="chip">nucleotide models</span><span class="chip">external label audit</span><span class="chip">lambda sweep</span></div>')
add('<h2>The ask</h2><p class="sub">Score your model on our sealed split, or bring a holdout you trust.</p>')
add('<h2>Backup: agent traces</h2><p class="sub">Six tasks, two sandboxes, three models, 108 traces. Round 1: 18/72 correct, because the gold contradicted the prompt; kept on record.</p>', "bk1")
add('<h2>Backup: host and region defined</h2><p class="sub">Host class: avian, human, swine, equine, canine, bovine, feline, other mammal, bat. Region: six continental groups. Details on the dashboard.</p>', "bk2")
slides = "".join(S(R(inner), anchor and anchor or f"s{i+1}", i + 1) if True else "" for i, (inner, anchor) in enumerate(d))
# add explicit numeric anchors as well
slides = "".join(f'<span id="s{i+1}"></span>' + S(R(inner), anchor, i + 1) for i, (inner, anchor) in enumerate(d))
open(os.path.join(ROOT, "docs/deck.html"), "w", encoding="utf-8", newline="\n").write(
    page("mockcheck story deck", "deck.html", slides))
print("built", len(d), "deck slides")

import re as _re
items = []
for line in open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8"):
    line = line.rstrip()
    if line.startswith("## "): items.append(f"<h2>{html.escape(line[3:])}</h2>")
    elif line.startswith("- "): items.append(f'<p class="sub" style="text-align:left">{html.escape(line[2:])}</p>')
cl = '<section class="slide"><div class="in"><h1>Changelog</h1>' + "".join(items) + "</div></section>"
open(os.path.join(ROOT, "docs/changelog.html"), "w", encoding="utf-8", newline="\n").write(page("mockcheck changelog", "changelog.html", cl, snap=False))
