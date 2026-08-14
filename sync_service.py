import os
import sys
import time
import signal
from pathlib import Path
import subprocess

PID_FILE = Path(__file__).resolve().parent.parent / "deloitte_agent_data" / "sync_service.pid"
LOG_FILE = PID_FILE.with_suffix('.log')


def is_running(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def start(interval_minutes: int = 60):
    if PID_FILE.exists():
        try:
            pid = int(PID_FILE.read_text())
            if is_running(pid):
                print(f"Sync service already running (pid={pid})")
                return
        except Exception:
            pass

    script = Path(__file__).resolve()
    python = sys.executable
    # Launch background process
    cmd = [python, str(script), "run", str(interval_minutes)]
    with open(LOG_FILE, "a") as out:
        p = subprocess.Popen(cmd, stdout=out, stderr=out, preexec_fn=os.setpgrp)
    PID_FILE.write_text(str(p.pid))
    print(f"Started sync service (pid={p.pid}), logging to {LOG_FILE}")


def stop():
    if not PID_FILE.exists():
        print("Sync service not running (no pid file)")
        return
    try:
        pid = int(PID_FILE.read_text())
        os.kill(pid, signal.SIGTERM)
        print(f"Stopped sync service (pid={pid})")
    except Exception as exc:
        print(f"Failed to stop service: {exc}")
    finally:
        try:
            PID_FILE.unlink()
        except Exception:
            pass


def status():
    if not PID_FILE.exists():
        print("Sync service not running")
        return
    try:
        pid = int(PID_FILE.read_text())
        print(f"Sync service pid={pid}, running={is_running(pid)}")
    except Exception:
        print("Sync service pid file invalid")


def run_loop(interval_minutes: int = 60):
    from . import ingest
    from .retrieval import SimpleDocumentIndex
    DATA_DIR = Path(__file__).resolve().parent.parent / "deloitte_agent_data"
    output_dir = DATA_DIR
    index_path = DATA_DIR / "document_index.json"
    print(f"Starting sync loop: ingest every {interval_minutes} minutes")
    try:
        while True:
            try:
                print("Sync pass: extracting files...")
                extracted = ingest.extract_text_from_directory(str(Path(__file__).resolve().parent.parent), excluded_roots={output_dir})
                ingest.save_extracted_text(extracted, output_dir)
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
                print(f"Indexed {len(index.documents)} documents")
            except Exception as exc:
                print(f"Sync pass failed: {exc}")
            time.sleep(interval_minutes * 60)
    except KeyboardInterrupt:
        print("Sync service interrupted by KeyboardInterrupt")


def main(argv=None):
    argv = argv or sys.argv[1:]
    if not argv:
        print("sync_service: no args (start|stop|status|run)")
        return
    cmd = argv[0]
    if cmd == "start":
        start(int(argv[1]) if len(argv) > 1 else 60)
    elif cmd == "stop":
        stop()
    elif cmd == "status":
        status()
    elif cmd == "run":
        run_loop(int(argv[1]) if len(argv) > 1 else 60)
    else:
        print("Unknown command")


if __name__ == "__main__":
    main()
