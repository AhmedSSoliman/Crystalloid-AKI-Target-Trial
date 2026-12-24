#!/bin/bash
#SBATCH --job-name=mimic_no_los
#SBATCH --account=prismap-ai-core
#SBATCH --partition=hpg-default
#SBATCH --cpus-per-task=16
#SBATCH --mem=64gb
#SBATCH --time=04:00:00
#SBATCH --output=/blue/prismap-ai-core/Ahmed/DigitalTwins/MDT/CausalAI/01_mimic/logs/mimic_no_los_%j.log
export PIP_CACHE_DIR="/blue/prismap-ai-core/Ahmed/.cache/pip"
export HF_HUB_CACHE="/blue/prismap-ai-core/Ahmed/.cache/huggingface"
set -euo pipefail
umask 077
# MIMIC LR vs NS rerun without los_hours (total ICU LOS, post-treatment).
ROOT=/blue/prismap-ai-core/Ahmed/DigitalTwins/MDT/CausalAI
export MIMIC_OUT=$ROOT/01_mimic/analysis/results_no_los
export MPLBACKEND=Agg
PQ=$ROOT/parquet/cohort_enriched.parquet
cd $ROOT/01_mimic/analysis
/blue/prismap-ai-core/Ahmed/envs/prismap_digitaltwin_env/bin/python full_analysis.py --parquet $PQ --n-boot 200
/blue/prismap-ai-core/Ahmed/envs/prismap_digitaltwin_env/bin/python sensitivity_analyses.py --parquet $PQ --n-boot 200
/blue/prismap-ai-core/Ahmed/envs/prismap_digitaltwin_env/bin/python ps_matching.py --parquet $PQ --n-boot 200
/blue/prismap-ai-core/Ahmed/envs/prismap_digitaltwin_env/bin/python extended_analyses.py --parquet $PQ --n-boot 200
