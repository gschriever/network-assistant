#!/usr/bin/env bash
# Helper: run full sync (ingest folder, build index)
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

echo "Running ingestion..."
python main.py ingest-folder "$(dirname "$ROOT_DIR")" --output "$ROOT_DIR/../deloitte_agent_data"

echo "Building index..."
python main.py build-index "$ROOT_DIR/../deloitte_agent_data" --index-path "$ROOT_DIR/../deloitte_agent_data/document_index.json"

echo "Done."
