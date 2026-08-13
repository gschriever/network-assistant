# Deloitte Networking Email Assistant

This prototype is designed to grow into a local assistant that:

- ingests Deloitte documents and local notes
- builds contact memory from your email and document history
- generates email drafts in your style
- syncs with Gmail for inbox awareness

## What to do next

1. Install dependencies in a virtual environment.
2. Run `python -m deloitte_agent.main ingest-folder <path>` to index the Deloitte folder.
3. Add Gmail OAuth credentials in `credentials.json` to enable `sync-gmail`.
4. Extend the prompt engine with your own email examples and writing style.
