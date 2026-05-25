# Gmail Local MCP Server

A local Model Context Protocol (MCP) server that provides AI agents with secure, read-only access to your personal Gmail account. This project is built using Python and the `FastMCP` framework, completely bypassing the limitations of Google Workspace enterprise-only MCPs.

📖 **Full Tutorial:** Learn how to set this up step-by-step on my blog:  
[Build a Local Gmail MCP Server](https://www.roberthc.dev/blog/build-local-gmail-mcp)

## Features
- `gmail_list_messages`: Search and list recent emails in your inbox.
- `gmail_get_message`: Read the full body content of a specific email.
- **Privacy First:** Runs 100% locally on your machine. Your emails are never sent to third-party MCP hubs.

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone https://github.com/PepoBJ/gmail-local-mcp.git
   cd gmail-local-mcp
   ```

2. **Set up Python virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Google Cloud Setup:**
   - Go to Google Cloud Console and enable the **Gmail API**.
   - Create a Desktop OAuth 2.0 Client ID.
   - Download the JSON file, rename it to `credentials.json`, and place it in this folder.
   - *Note: Ensure your Google Cloud OAuth Consent Screen is set to "External" and you add your email as a Test User.*

4. **Connect to your Agent:**
   Point your AI Agent's MCP configuration to this server:
   ```json
   "gmail-local": {
     "command": "/path/to/gmail-local-mcp/venv/bin/python",
     "args": ["/path/to/gmail-local-mcp/server.py"]
   }
   ```

## Disclaimer
Do not commit `credentials.json` or `token.json` to version control. They are ignored by default in the provided `.gitignore`.
