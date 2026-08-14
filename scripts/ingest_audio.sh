#!/usr/bin/env bash
# Helper: transcribe an audio file using existing transcribe script if present
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "${ROOT_DIR}/.."

if [ -f "POST GSAP/pre start date networking/transcribe.py" ]; then
  echo "Found existing transcribe.py — running it"
  python "POST GSAP/pre start date networking/transcribe.py"
  echo "Transcription complete — check output files in current directory."
else
  echo "No transcribe.py found in expected path. Please run your transcription script manually or add one to POST GSAP/pre start date networking/"
  exit 1
fi
