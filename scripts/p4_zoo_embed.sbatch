#!/usr/bin/env bash
#SBATCH --job-name=mockcheck-zooembed
#SBATCH --account=b.gyori
#SBATCH --partition=gpu-short
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --time=01:00:00
#SBATCH --output=/scratch/shenoy.am/mockcheck/logs/zooembed.%j.out
# ESM-2 embeddings for the zoo harness. Resumable (skips finished outputs). Yields to labmates waiting on gpu/gpu-short.
set -uo pipefail
S=/scratch/shenoy.am/mockcheck
. "$S/env_ft/bin/activate"
export HF_HOME=$S/hf HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false
cd "$S/repo"
( while true; do sleep 90
    W=$(squeue -A b.gyori,m.minkara -p gpu,gpu-short -t PD -h -o "%u" | grep -v '^shenoy.am$' | wc -l)
    if [ "$W" -gt 0 ]; then echo "YIELD: labmate waiting"; scancel "$SLURM_JOB_ID"; exit 0; fi
  done ) &
WATCH=$!; trap 'kill $WATCH 2>/dev/null' EXIT
for M in ${MODELS:-esm2_35m esm2_150m}; do python scripts/p4_zoo_embed.py --model "$S/models/$M" --out "$S/out/zoo/$M.npz"; done
echo ZOOEMBED_DONE
