# CHANGELOG (decisions taken on defaults; reverse by the note on each line)

## 2026-12-13
- Added `/pitch.html`, `/present.html`, `/deck.html`, `DECK-README.md`, built by `scripts/build_kit.py`. Why: standing presentation-kit rule. Reverse: delete those files and rerun deploy.
- Primary deck audience set to "biosecurity evaluation lead" (assumption). Reverse: edit the line in `DECK-README.md` and the deck title slide in `build_kit.py`.
- 3D hero is a CSS stand-in; Blender renders deferred until the resource guard reads OK. Reverse/upgrade: render with the kit recipe and replace the `.slabs` block.
- Ran the 3-mer zoo baseline on CPU (guard WARN was disk only). Next default: ESM-2 150M/650M embeddings on gpu-short, resumable, yield watcher on.
- Prepared ESM-2 150M embedding job (`scripts/p4_zoo_embed.{py,sbatch}`, weights copied to Explorer models/esm2_150m). Submitted as 12632761 then cancelled: a labmate (h.elbohy) has 8 jobs waiting on gpu and our sibling sessions already have 3 pending, so fair-use says wait. Resubmit with `sbatch scripts/p4_zoo_embed.sbatch` from the cluster repo when `squeue -A b.gyori,m.minkara -p gpu,gpu-short -t PD` shows no labmate jobs. 650M not fetched (size, guard WARN).
