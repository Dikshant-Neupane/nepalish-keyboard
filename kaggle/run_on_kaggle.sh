#!/usr/bin/env bash
# One Kaggle run only. Token from environment, never written to disk.
# Usage: KAGGLE_API_TOKEN=... bash kaggle/run_on_kaggle.sh
set -euo pipefail
cd "$(dirname "$0")/.."
KAGGLE=~/workspace/.scratch-venvs/kaggle-cli/bin/kaggle
: "${KAGGLE_API_TOKEN:?set KAGGLE_API_TOKEN in environment}"
# dataset (private), zip mode per standing rule; create, or version if exists
if ! $KAGGLE datasets create -p kaggle/dataset --dir-mode zip; then
  $KAGGLE datasets version -p kaggle/dataset -m "nepalish data v1" --dir-mode zip
fi
# kernel slug differs from dataset slug; T4 accelerator, ~minutes of GPU, far under 30h/week
$KAGGLE kernels push -p kaggle/kernel --accelerator NvidiaTeslaT4
$KAGGLE kernels status nforneura/nepalish-keyboard-train-v1
