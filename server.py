import os.path
import base64
from email.message import EmailMessage

from mcp.server.fastmcp import FastMCP
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# If modifying these scopes, delete the file token.json.
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

# Initialize FastMCP server
mcp = FastMCP("Gmail Local Server")

def get_gmail_service():
    """Shows basic usage of the Gmail API."""
    creds = None
    token_path = os.path.join(os.path.dirname(__file__), "token.json")
    creds_path = os.path.join(os.path.dirname(__file__), "credentials.json")
    
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)
        
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(creds_path):
                raise FileNotFoundError(f"Missing {creds_path}. Please create a Desktop OAuth client in GCP and save it here.")
            flow = InstalledAppFlow.from_client_secrets_file(
                creds_path, SCOPES
            )
            creds = flow.run_local_server(port=0)
            
        with open(token_path, "w") as token:
            token.write(creds.to_json())

    service = build("gmail", "v1", credentials=creds)
    return service

@mcp.tool()
def gmail_list_messages(max_results: int = 10, query: str = "") -> str:
    """Lists recent emails from the Gmail account."""
    try:
        service = get_gmail_service()
        results = service.users().messages().list(
            userId="me", maxResults=max_results, q=query
        ).execute()
        
        messages = results.get("messages", [])

        if not messages:
            return "No messages found."
            
        output = []
        for msg in messages:
            msg_details = service.users().messages().get(
                userId="me", id=msg["id"], format="metadata", metadataHeaders=["Subject", "From", "Date"]
            ).execute()
            
            headers = msg_details["payload"]["headers"]
            subject = next((h["value"] for h in headers if h["name"] == "Subject"), "No Subject")
            sender = next((h["value"] for h in headers if h["name"] == "From"), "Unknown Sender")
            date = next((h["value"] for h in headers if h["name"] == "Date"), "Unknown Date")
            
            output.append(f"ID: {msg['id']}\nFrom: {sender}\nSubject: {subject}\nDate: {date}\nSnipppet: {msg_details.get('snippet', '')}\n---")
            
        return "\n".join(output)
        
    except Exception as e:
        return f"Error: {e}"

@mcp.tool()
def gmail_get_message(message_id: str) -> str:
    """Retrieves the full content of a specific email message."""
    try:
        service = get_gmail_service()
        msg = service.users().messages().get(
            userId="me", id=message_id, format="full"
        ).execute()
        
        payload = msg.get("payload", {})
        headers = payload.get("headers", [])
        
        subject = next((h["value"] for h in headers if h["name"] == "Subject"), "No Subject")
        sender = next((h["value"] for h in headers if h["name"] == "From"), "Unknown Sender")
        
        body_data = ""
        if "data" in payload.get("body", {}):
            body_data = base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8")
        elif "parts" in payload:
            for part in payload["parts"]:
                if part.get("mimeType") == "text/plain":
                    if "data" in part.get("body", {}):
                        body_data += base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8")
                elif part.get("mimeType") == "text/html" and not body_data:
                    if "data" in part.get("body", {}):
                        body_data += "(HTML Content)\n" + base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8")
                        
        if not body_data:
            body_data = "(No text body found)"
            
        return f"Subject: {subject}\nFrom: {sender}\n\nBody:\n{body_data}"
        
    except Exception as e:
        return f"Error: {e}"

if __name__ == "__main__":
    mcp.run()
