# Deloitte Networking Agent Prototype

A local prototype for ingesting Deloitte documents, transcribing audio, syncing Gmail, and generating contact-aware email suggestions.

## Goals

- Extract text from `PDF`, `DOCX`, `PPTX`, and `TXT` files in your Deloitte folder.
- Support audio transcription as a later step.
- Provide a Gmail connector skeleton for inbox sync and reply generation.
- Store contact summaries and allow retrieval-friendly data organization.

## Quick start

1. Create and activate a Python environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Ingest a folder:
   ```bash
   python -m deloitte_agent.main ingest-folder "/Users/Gillian/gdrive_sync/Gills_Docs/Deloitte"
   ```

3. Add Gmail credentials later in `credentials.json` and use the `sync-gmail` command.

## Next steps

- Add vector store / retrieval for document and email context.
- Add LLM prompt templates for reply drafting.
- Add automatic Gmail inbox polling and follow-up state.
- Add a local “contact memory” store for each person.
