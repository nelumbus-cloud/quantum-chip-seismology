#!/bin/bash
# Run one QEC-seismology experiment on a babbage compute node.
# Usage (from the repo root):  sbatch scripts/run_seismo.slurm exp2_detect
# Experiments: exp1_localize exp2_detect exp3_tomography exp4_decode exp5_array exp6_crb exp8_array_tomo exp9_array_decode exp4_confirm
# Note: each experiment overwrites its files in results/ when it finishes.
#SBATCH --job-name=seismo
#SBATCH --partition=research-cpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=48G
#SBATCH --time=12:00:00
#SBATCH --output=logs/%x-%j.out

set -euo pipefail
EXP=${1:?usage: sbatch scripts/run_seismo.slurm <experiment name, e.g. exp2_detect>}
cd "$SLURM_SUBMIT_DIR"
echo "host $(hostname)  exp $EXP  start $(date)"
.venv-seismo/bin/python -u -m "src.seismo.$EXP"
echo "done $(date)"
