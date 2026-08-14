import os
from pathlib import Path
from typing import List


SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


class GmailClient:
    def __init__(self, credentials_path: str = "credentials.json", token_path: str = "token.json"):
        self.credentials_path = Path(credentials_path)
        self.token_path = Path(token_path)
        # Delay heavy/google imports until authorization is requested
        self.creds = None
        self.service = None

    def authorize(self):
        try:
            from google.auth.transport.requests import Request
            from google.oauth2.credentials import Credentials
            from google_auth_oauthlib.flow import InstalledAppFlow
            from googleapiclient.discovery import build
        except Exception as e:
            raise RuntimeError(
                "Missing Google API dependencies. Install google-auth-oauthlib and google-api-python-client."
            ) from e

        creds = None
        if self.token_path.exists():
            creds = Credentials.from_authorized_user_file(self.token_path, SCOPES)
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(str(self.credentials_path), SCOPES)
                creds = flow.run_local_server(port=0)
            with open(self.token_path, "w", encoding="utf-8") as token:
                token.write(creds.to_json())

        self.creds = creds
        self.service = build("gmail", "v1", credentials=self.creds)
        return creds

    def list_labels(self) -> List[str]:
        if not self.service:
            self.authorize()
        results = self.service.users().labels().list(userId="me").execute()
        labels = results.get("labels", [])
        return [label["name"] for label in labels]

    def list_messages(self, query: str = "") -> List[dict]:
        if not self.service:
            self.authorize()
        response = self.service.users().messages().list(userId="me", q=query).execute()
        messages = response.get("messages", [])
        return messages

    def get_message(self, msg_id: str) -> dict:
        if not self.service:
            self.authorize()
        return self.service.users().messages().get(userId="me", id=msg_id, format="full").execute()

    def _decode_part(self, part: dict) -> str:
        import base64

        body = part.get("body", {})
        data = body.get("data")
        if not data:
            return ""
        # base64 urlsafe decode
        padding = 4 - (len(data) % 4)
        if padding:
            data += "=" * padding
        try:
            decoded = base64.urlsafe_b64decode(data.encode("utf-8"))
            return decoded.decode("utf-8", errors="ignore")
        except Exception:
            return ""

    def _extract_text_from_payload(self, payload: dict) -> str:
        # recursive extraction of text/plain parts
        parts = []
        mime = payload.get("mimeType", "")
        if mime == "text/plain":
            parts.append(self._decode_part(payload))
        for part in payload.get("parts", []) or []:
            parts.append(self._extract_text_from_payload(part))
        return "\n".join(p for p in parts if p)

    def fetch_and_save_messages(self, query: str, output_dir: str, max_results: int = 100) -> int:
        if not self.service:
            self.authorize()
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)
        response = self.service.users().messages().list(userId="me", q=query, maxResults=max_results).execute()
        messages = response.get("messages", [])
        count = 0
        for m in messages:
            try:
                full = self.get_message(m["id"])
                headers = {}
                for h in full.get("payload", {}).get("headers", []):
                    headers[h.get("name")] = h.get("value")
                body_text = self._extract_text_from_payload(full.get("payload", {}))
                filename = out / (m["id"] + ".txt")
                with open(filename, "w", encoding="utf-8") as f:
                    f.write("--- HEADERS ---\n")
                    for k, v in headers.items():
                        f.write(f"{k}: {v}\n")
                    f.write("\n--- BODY ---\n")
                    f.write(body_text or full.get("snippet", ""))
                count += 1
            except Exception as exc:
                print(f"Failed to fetch message {m.get('id')}: {exc}")
        return count
