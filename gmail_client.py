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
