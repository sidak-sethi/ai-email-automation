# 📧 Email Automation Application

A premium, AI-powered email automation tool that researches companies, personalizes outreach, and automates communication via Gmail.

---

## 🚀 Overview

This application streamlines business outreach by:
1.  **Extracting Data**: Reading member/company information from Excel spreadsheets.
2.  **AI Research**: Using **Groq AI** to gather deep insights about each company.
3.  **Smart Personalization**: Crafting unique, context-aware emails tailored to each recipient.
4.  **Automated Sending**: Dispatching emails via the **Gmail API** with safety controls and dry-run capabilities.

---

## ✨ Features

- 🖥️ **Dual Interface**: Use the command line for automation or the intuitive GUI for ease of use.
- 🔍 **Real-time Research**: Deep-dives into company industries, goals, and news.
- ✉️ **Dynamic Templates**: Highly customizable email formats with HTML support.
- 🛡️ **Safety First**: Dry-run mode for previews and built-in rate limiting.
- 📊 **Detailed Logs**: Comprehensive tracking of research and sending progress.
- 🧪 **Self-Diagnostic**: Built-in setup checker to ensure all keys and files are ready.

---

## 📁 Project Structure

```text
Email Automation/
├── assets/
│   ├── images/         # Logos and graphics
│   └── pdfs/           # Attachments and documents
├── data/
│   └── companies/      # Excel lead lists
├── templates/          # Email and prompt templates
├── main.py             # CLI Entry point
├── gui_app.py          # GUI Entry point
├── test_setup.py       # Setup verification tool
├── config.py           # Centralized configuration
├── requirements.txt    # Dependency list
└── .env                # Private API keys (gitignored)
```

---

## 🛠️ Installation & Setup

### 1. Requirements
- Python 3.8+
- [Groq API Key](https://console.groq.com/)
- [Google Cloud Credentials](https://console.cloud.google.com/) (Gmail API enabled)

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Configuration
Create a `.env` file in the root directory:
```env
GROQ_API_KEY=your_key_here
SENDER_EMAIL=your_email@gmail.com
GMAIL_CREDENTIALS_FILE=credentials.json
GMAIL_TOKEN_FILE=token.json
```

### 4. Verify Setup
Run the diagnostic tool to check your configuration:
```bash
python test_setup.py
```

---

## 📖 Usage

### 🖥️ GUI Version (Recommended)
Launch the user-friendly interface:
```bash
python gui_app.py
```

### ⌨️ CLI Version
Run the automation from the terminal:
```bash
# Basic run
python main.py data/companies/Member_List.xlsx

# Dry run (highly recommended for first use)
python main.py data/companies/Member_List.xlsx --dry-run
```

---

## ⚙️ Configuration

- **Prompting**: Edit `templates/email_prompt.txt` to change how AI researches companies.
- **Templates**: Modify `templates/sample_email_template.txt` for the email body.
- **Signature**: Update `templates/fyi_signature_extras.html` for branding.

---

## 🔒 Security

- Your API keys are kept safe in `.env`.
- `token.json` stores your OAuth session securely.
- Always use `--dry-run` when testing new templates.

---

## 📄 License
MIT License. Created with ❤️ for advanced business outreach.