# Deloitte Networking Agent — Protocol

## Purpose
This repository contains a local prototype agent to help ingest Deloitte-related documents, audio, and email threads, maintain a local contact memory, and draft email replies using a cloud LLM. The system is designed to keep all user data local (in `deloitte_agent_data`) and to avoid automatic uploads of sensitive data.

## Goals
- Keep all extracted data, transcripts, and synchronized email content stored locally under `deloitte_agent_data/`.
- Allow manual activation of sync tasks (Gmail sync, audio transcription, spreadsheet ingestion) through the CLI or by following commands in this chat.
- Provide a consistent protocol for how the system should behave when encountering new data, errors, and edge cases.

## Where data lives
- Extracted documents and generated files: `deloitte_agent_data/`
- Contact memory: `deloitte_agent_data/contacts.json`
- Local index: `deloitte_agent_data/document_index.json`

Note: `deloitte_agent_data/` is included in `.gitignore` by default to avoid accidentally committing extracted content.

## Activation & Sync Protocol
1. Manual activation: the user uses the CLI or this chat to trigger operations.
   - Example: `python main.py ingest-folder "/path/to/Deloitte"`
   - Example: `python main.py sync-gmail --credentials credentials.json --token token.json`
   - Example: `python main.py ingest-audio "/path/to/audio.wav"` (future)

2. Authentication: Gmail sync uses OAuth via a local browser flow. The token is stored locally in `token.json` and is ignored by git.

3. Error handling:
   - If extraction fails for a file, the file is logged and skipped. Failures are non-blocking.
   - If Gmail OAuth fails, follow the printed instructions to re-authenticate with your Google account.

4. Data lifecycle
   - The system does not delete original files. It only writes extracted text and metadata under `deloitte_agent_data/`.
   - The user may periodically backup or remove old extracted data; the system will re-ingest files if requested.

## How to incorporate new spreadsheet versions
- Replace the spreadsheet file in your `Deloitte/` folder.
- Run: `python main.py ingest-folder "/path/to/Deloitte" --output deloitte_agent_data`
- Optionally rebuild the index: `python main.py build-index deloitte_agent_data --index-path deloitte_agent_data/document_index.json`

## LLM usage without API keys
- The prototype supports cloud LLMs via API keys (OpenAI). If you prefer not to store API keys, use this chat to request draft generation. The workflow is:
  1. Use the CLI to sync and prepare context locally.
  2. Ask this chat to `draft-reply` for a query; the agent will retrieve local context and produce a prompt.
  3. You can run the prompt through your preferred ChatGPT web session manually (copy/paste) to generate the reply.

## Delegating subtasks to separate agents
- The system can be organized logically into sub-agents: "ingest-agent", "transcribe-agent", "gmail-agent", "memory-agent", and "draft-agent". Each agent has its own responsibilities and context.
- For now, we keep them as separate modules and CLI commands. If you later want automated orchestration, we can move to an agent framework.

## Security & Privacy
- Do not commit `deloitte_agent_data/` or `token.json` to any public repository.
- Review `PROTOCOL.md` before sharing repository contents externally.

## Contact
If you want changes to this protocol, edit this file and commit locally.
