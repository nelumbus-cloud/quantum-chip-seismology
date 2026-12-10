#!/bin/bash
# Run one module of src/seismo on a Slurm compute node (32 cores).
# Usage (from the repo root):  sbatch scripts/run_seismo.slurm exp4_confirm
# Heavy modules: exp4_confirm exp5_array exp5_baseline exp9_array_decode exp11_pde exp12_scale_faults exp13_sandwich
# Uses .venv/bin/python (set SEISMO_PYTHON to use another). Set the partition below to one on your cluster. Each module overwrites its files in results/ when it finishes.
#SBATCH --job-name=seismo
#SBATCH --partition=research-cpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=48G
#SBATCH --time=12:00:00
#SBATCH --output=logs/%x-%j.out

set -euo pipefail
EXP=${1:?usage: sbatch scripts/run_seismo.slurm <module name, e.g. exp4_confirm>}
cd "$SLURM_SUBMIT_DIR"
echo "host $(hostname)  exp $EXP  start $(date)"
"${SEISMO_PYTHON:-.venv/bin/python}" -u -m "src.seismo.$EXP"
echo "done $(date)"
