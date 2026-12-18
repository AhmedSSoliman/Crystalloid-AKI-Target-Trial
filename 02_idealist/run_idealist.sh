#!/bin/bash
# IDEALIST LR vs NS  —  Master run script
# ==========================================
# Orchestrates: extract_cohort → full_analysis → sensitivity_analyses → figures
#
# Usage (login node, interactive):
#   bash run_idealist.sh
#
# Usage (HiPerGator sbatch):
#   sbatch run_idealist.sh
#
#SBATCH --job-name=idealist_causal
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=128gb
#SBATCH --time=03:00:00
#SBATCH --partition=hpg-default
#SBATCH --account=prismap-ai-core
#SBATCH --output=/blue/prismap-ai-core/Ahmed/DigitalTwins/MDT/CausalAI/02_idealist/logs/idealist_%j.out
#SBATCH --mail-type=END,FAIL

# Package and model caches on /blue, set here so the job does not rely on ~/.bashrc
export PIP_CACHE_DIR="/blue/prismap-ai-core/Ahmed/.cache/pip"
export HF_HUB_CACHE="/blue/prismap-ai-core/Ahmed/.cache/huggingface"

set -euo pipefail

ROOT=/blue/prismap-ai-core/Ahmed/DigitalTwins/MDT/CausalAI/02_idealist
PY=/blue/prismap-ai-core/Ahmed/envs/prismap_digitaltwin_env/bin/python
# Corrected results go to their own folder; the earlier results in analysis/ are left as they were.
export IDEALIST_OUT="${IDEALIST_OUT:-${ROOT}/analysis/results_corrected}"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONUNBUFFERED=1
export JOBLIB_TEMP_FOLDER="${SLURM_TMPDIR:-/tmp}"
mkdir -p "${IDEALIST_OUT}"
umask 077
cd "${ROOT}/analysis"
echo "Start $(date) on $(hostname), output ${IDEALIST_OUT}"

COHORT="${IDEALIST_OUT}/cohort_idealist.parquet"
[[ -f "${COHORT}" ]] || "${PY}" extract_cohort.py --out "${COHORT}"
"${PY}" full_analysis.py --parquet "${COHORT}"
"${PY}" sensitivity_analyses.py
"${PY}" make_figures_idealist.py
echo "Done $(date)"
