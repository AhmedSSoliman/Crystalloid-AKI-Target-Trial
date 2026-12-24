#!/bin/bash
#SBATCH --job-name=mimic_pre_t0
#SBATCH --account=prismap-ai-core
#SBATCH --partition=hpg-default
#SBATCH --cpus-per-task=16
#SBATCH --mem=16gb
#SBATCH --time=04:00:00
#SBATCH --output=/blue/prismap-ai-core/Ahmed/DigitalTwins/MDT/CausalAI/01_mimic/logs/mimic_pre_t0_%j.log
export PIP_CACHE_DIR="/blue/prismap-ai-core/Ahmed/.cache/pip"
export HF_HUB_CACHE="/blue/prismap-ai-core/Ahmed/.cache/huggingface"
set -euo pipefail
umask 077
# MIMIC LR vs NS rerun: total GCS, and comorbidities from admissions before the first fluid.
ROOT=/blue/prismap-ai-core/Ahmed/DigitalTwins/MDT/CausalAI
export MIMIC_OUT=$ROOT/01_mimic/analysis/results_pre_t0
export MPLBACKEND=Agg
PQ=$ROOT/parquet/cohort_pre_t0.parquet
cd $ROOT/01_mimic/analysis
[ -s "$PQ" ] || /blue/prismap-ai-core/Ahmed/envs/prismap_digitaltwin_env/bin/python extract_pre_t0_confounders.py --parquet $ROOT/parquet/cohort_enriched.parquet \
    --mimic /blue/prismap-ai-core/Ahmed/DigitalTwins/MDT/mimiciv/3.1 --out $PQ
/blue/prismap-ai-core/Ahmed/envs/prismap_digitaltwin_env/bin/python full_analysis.py --parquet $PQ --n-boot 200
/blue/prismap-ai-core/Ahmed/envs/prismap_digitaltwin_env/bin/python sensitivity_analyses.py --parquet $PQ --n-boot 200
/blue/prismap-ai-core/Ahmed/envs/prismap_digitaltwin_env/bin/python ps_matching.py --parquet $PQ --n-boot 200
/blue/prismap-ai-core/Ahmed/envs/prismap_digitaltwin_env/bin/python extended_analyses.py --parquet $PQ --n-boot 200
/blue/prismap-ai-core/Ahmed/envs/prismap_digitaltwin_env/bin/python covariate_variants.py --parquet $PQ --n-boot 200
/blue/prismap-ai-core/Ahmed/envs/prismap_digitaltwin_env/bin/python make_figures.py --parquet $PQ
