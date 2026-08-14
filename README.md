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

## No-API-key workflow (manual ChatGPT web UI)

If you prefer not to use an API key, follow this manual flow:

1. Use the CLI to prepare local context and index:

```bash
python main.py ingest-folder "/path/to/Deloitte" --output "deloitte_agent_data"
python main.py build-index "deloitte_agent_data" --index-path "deloitte_agent_data/document_index.json"
python main.py style-preview --max 5
```

2. Ask this chat (or copy the retrieved context) to build a prompt. For example, run:

```bash
python main.py draft-reply "Draft a follow-up email to Alex about Deloitte project opportunities" --index-path "deloitte_agent_data/document_index.json" --top-k 5
```

If you don't want the CLI to call the cloud LLM, the draft output will contain the assembled prompt and context; copy that prompt into the ChatGPT web UI to generate the final email.

3. Copy the generated reply from ChatGPT web and paste into Gmail.

This keeps all context local and avoids storing API keys on disk.

## Style corpus

You can import your best email examples for the assistant to mimic:

```bash
# import example TXT files from a folder
python main.py style-import "/path/to/example_emails"

# list stored examples
python main.py style-list

# show preview snippet used for prompting
python main.py style-preview --max 5
```

The style examples are stored in `deloitte_agent_data/style_corpus.json`.
