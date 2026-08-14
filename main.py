import argparse
import os
from pathlib import Path

try:
    from . import ingest
    from .gmail_client import GmailClient
    from .contacts import ContactMemory
    from .retrieval import SimpleDocumentIndex
    from .llm_client import CloudLLMClient
except Exception:
    # Allow running main.py directly (not as a package)
    import ingest
    from gmail_client import GmailClient
    from contacts import ContactMemory
    from retrieval import SimpleDocumentIndex
    from llm_client import CloudLLMClient

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT.parent / "deloitte_agent_data"


def parse_args():
    parser = argparse.ArgumentParser(
        description="Deloitte networking agent prototype CLI"
    )
    subparsers = parser.add_subparsers(dest="command")

    ingest_parser = subparsers.add_parser(
        "ingest-folder", help="Extract text from documents in a folder"
    )
    ingest_parser.add_argument("folder", type=str, help="Source folder to ingest")
    ingest_parser.add_argument(
        "--output", type=str, default=str(DATA_DIR), help="Output folder for extracted text"
    )

    subparsers.add_parser("list-supported", help="List supported file extensions")

    gmail_parser = subparsers.add_parser(
        "sync-gmail", help="Attempt Gmail authorization and list labels"
    )
    gmail_parser.add_argument(
        "--credentials", type=str, default="credentials.json", help="OAuth2 credentials file"
    )
    gmail_parser.add_argument(
        "--token", type=str, default="token.json", help="Stored token file"
    )

    subparsers.add_parser("init-contacts", help="Initialize contact memory store")

    index_parser = subparsers.add_parser(
        "build-index", help="Build a local document index from extracted content"
    )
    index_parser.add_argument("folder", type=str, help="Folder containing extracted text output")
    index_parser.add_argument(
        "--index-path",
        type=str,
        default=str(DATA_DIR / "document_index.json"),
        help="Where to store the retrieval index",
    )

    fetch_parser = subparsers.add_parser("fetch-emails", help="Fetch emails via Gmail API and save locally")
    fetch_parser.add_argument("--credentials", type=str, default="credentials.json", help="OAuth2 credentials file")
    fetch_parser.add_argument("--token", type=str, default="token.json", help="Stored token file")
    fetch_parser.add_argument("--query", type=str, default="", help="Gmail search query (q)")
    fetch_parser.add_argument("--max", type=int, default=200, help="Max messages to fetch")
    fetch_parser.add_argument("--output", type=str, default=str(DATA_DIR / "emails"), help="Output folder for saved emails")

    reply_parser = subparsers.add_parser(
        "draft-reply", help="Draft a reply using the local document index and a cloud LLM"
    )
    reply_parser.add_argument("query", type=str, help="Query or topic to search for")
    reply_parser.add_argument(
        "--index-path",
        type=str,
        default=str(DATA_DIR / "document_index.json"),
        help="Path to the local retrieval index",
    )
    reply_parser.add_argument(
        "--top-k",
        type=int,
        default=5,
        help="How many relevant documents to include in the prompt",
    )
    reply_parser.add_argument(
        "--model",
        type=str,
        default="gpt-4o-mini",
        help="OpenAI model name to use for drafting",
    )

    style_parser = subparsers.add_parser("style-import", help="Import example emails into the style corpus")
    style_parser.add_argument("source", type=str, help="File or folder with example .txt files to import")

    style_list = subparsers.add_parser("style-list", help="List stored style examples")

    style_preview = subparsers.add_parser("style-preview", help="Print style corpus snippet")
    style_preview.add_argument("--max", type=int, default=5, help="Max examples to include")

    return parser.parse_args()


def main():
    args = parse_args()

    if args.command == "ingest-folder":
        output_dir = Path(args.output)
        output_dir.mkdir(parents=True, exist_ok=True)
        print(f"Ingesting folder {args.folder} into {output_dir}")
        extracted = ingest.extract_text_from_directory(args.folder, excluded_roots={output_dir})
        ingest.save_extracted_text(extracted, output_dir)
        print(f"Saved extracted text for {len(extracted)} files")

    elif args.command == "list-supported":
        print("Supported extensions:")
        print(" ".join(ingest.SUPPORTED_EXTENSIONS))

    elif args.command == "sync-gmail":
        client = GmailClient(credentials_path=args.credentials, token_path=args.token)
        labels = client.list_labels()
        print("Gmail labels:")
        for label in labels:
            print(f"- {label}")

    elif args.command == "init-contacts":
        store = ContactMemory(DATA_DIR / "contacts.json")
        store.initialize()
        print(f"Initialized contact memory at {store.path}")

    elif args.command == "build-index":
        index_path = Path(args.index_path)
        index = SimpleDocumentIndex(index_path)
        extracted = {}
        for path in Path(args.folder).rglob("*.txt"):
            if ".venv" in path.parts:
                continue
            try:
                extracted[path.relative_to(Path(args.folder)).as_posix()] = {
                    "path": str(path),
                    "extension": path.suffix.lower(),
                    "text": path.read_text(encoding="utf-8", errors="ignore"),
                }
            except Exception as exc:
                print(f"Skipping {path}: {exc}")
        index.add_documents(extracted)
        print(f"Built index with {len(index.documents)} documents at {index_path}")

    elif args.command == "draft-reply":
        index_path = Path(args.index_path)
        index = SimpleDocumentIndex(index_path)
        matches = index.search(args.query, top_k=max(1, args.top_k))
        if not matches:
            print("No relevant documents found for that query.")
            return

        context = "\n\n".join(
            f"Document: {m.get('relative_path', 'unknown')}\n{m.get('text', '')[:4000]}"
            for m in matches
        )

        llm = CloudLLMClient(model=args.model)
        draft = llm.generate_email_draft(
            user_query=args.query,
            context=context,
            style="professional, concise, warm, naturally like my networking emails",
        )
        print(draft)

    elif args.command == "start-sync-service":
        from .sync_service import start
        interval = 60
        start(interval)

    elif args.command == "stop-sync-service":
        from .sync_service import stop
        stop()

    elif args.command == "status-sync-service":
        from .sync_service import status
        status()

    elif args.command == "style-import":
        from .style_corpus import StyleCorpus
        src = Path(args.source)
        sc = StyleCorpus(DATA_DIR / "style_corpus.json")
        if src.is_file():
            text = src.read_text(encoding="utf-8", errors="ignore")
            sc.add_example(src.name, text)
            print(f"Imported: {src}")
        elif src.is_dir():
            count = 0
            for f in src.rglob("*.txt"):
                try:
                    text = f.read_text(encoding="utf-8", errors="ignore")
                    sc.add_example(f.name, text)
                    count += 1
                except Exception as exc:
                    print(f"Skipping {f}: {exc}")
            print(f"Imported {count} examples from {src}")
        else:
            print("Source not found")

    elif args.command == "style-list":
        from .style_corpus import StyleCorpus
        sc = StyleCorpus(DATA_DIR / "style_corpus.json")
        for ex in sc.list_examples():
            print(f"- {ex['name']}")

    elif args.command == "style-preview":
        from .style_corpus import StyleCorpus
        sc = StyleCorpus(DATA_DIR / "style_corpus.json")
        print(sc.build_style_snippet(max_examples=args.max))

    elif args.command == "sync-all":
        # A convenience command to ingest a folder, build index, and optionally sync gmail
        output_dir = Path(DATA_DIR)
        output_dir.mkdir(parents=True, exist_ok=True)
        print(f"Running full sync for folder {args.folder if hasattr(args, 'folder') else 'workspace Deloitte'}")
        source_folder = getattr(args, 'folder', None) or str(Path(__file__).resolve().parents[1])
        extracted = ingest.extract_text_from_directory(source_folder, excluded_roots={output_dir})
        ingest.save_extracted_text(extracted, output_dir)
        print(f"Saved extracted text for {len(extracted)} files to {output_dir}")
        # build index
        index_path = DATA_DIR / "document_index.json"
        index = SimpleDocumentIndex(index_path)
        extracted_files = {}
        for path in output_dir.rglob("*.txt"):
            try:
                extracted_files[path.relative_to(output_dir).as_posix()] = {
                    "path": str(path),
                    "extension": path.suffix.lower(),
                    "text": path.read_text(encoding="utf-8", errors="ignore"),
                }
            except Exception as exc:
                print(f"Skipping {path}: {exc}")
        index.add_documents(extracted_files)
        print(f"Built index with {len(index.documents)} documents at {index_path}")
        # optional gmail sync
        if hasattr(args, 'credentials') and args.credentials:
            try:
                client = GmailClient(credentials_path=args.credentials, token_path=getattr(args, 'token', 'token.json'))
                labels = client.list_labels()
                print("Gmail labels:")
                for label in labels:
                    print(f"- {label}")
            except Exception as exc:
                print(f"Gmail sync skipped/failed: {exc}")

    elif args.command == "fetch-emails":
        client = GmailClient(credentials_path=args.credentials, token_path=args.token)
        print("Authorizing Gmail and fetching messages (this will open a browser for OAuth if needed)...")
        try:
            count = client.fetch_and_save_messages(query=args.query, output_dir=args.output, max_results=args.max)
            print(f"Fetched and saved {count} messages to {args.output}")
        except Exception as exc:
            print(f"Failed to fetch emails: {exc}")

    else:
        print("No command selected. Use --help for available commands.")


if __name__ == "__main__":
    main()