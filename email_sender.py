import os
import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from typing import Dict, List
from config import Config
from bs4 import BeautifulSoup

class EmailSender:
    def __init__(self):
        self.service = None
        self.authenticate()
        
    def authenticate(self):
        """Authenticate with Gmail API"""
        creds = None
        
        # Check if token file exists
        if os.path.exists(Config.GMAIL_TOKEN_FILE):
            creds = Credentials.from_authorized_user_file(
                Config.GMAIL_TOKEN_FILE, Config.GMAIL_SCOPES
            )
        
        # If no valid credentials available, let user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(Config.GMAIL_CREDENTIALS_FILE):
                    raise FileNotFoundError(
                        f"Credentials file '{Config.GMAIL_CREDENTIALS_FILE}' not found. "
                        "Please download it from Google Cloud Console."
                    )
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    Config.GMAIL_CREDENTIALS_FILE, Config.GMAIL_SCOPES
                )
                creds = flow.run_local_server(port=0)
            
            # Save credentials for next run
            with open(Config.GMAIL_TOKEN_FILE, 'w') as token:
                token.write(creds.to_json())
        
        # Build the Gmail service
        self.service = build('gmail', 'v1', credentials=creds)
        
        # Verify sender email
        if not Config.SENDER_EMAIL:
            raise ValueError("SENDER_EMAIL not found in environment variables")
    
    def fix_html(self, html: str) -> str:
        """Auto-fix HTML using BeautifulSoup to ensure all tags are closed"""
        soup = BeautifulSoup(html, 'html.parser')
        return str(soup)
    
    def create_email_message(self, 
                           to_email: str, 
                           subject: str, 
                           body: str,
                           sender_name: str = "Your Name",
                           attachment_path: str = Config.DEFAULT_ATTACHMENT,
                           cc_email: str = "outreach.fyi@gmail.com") -> Dict:
        """Create email message with PDF attachment and CC"""
        # Append FYI logo and hyperlinks after the main body
        extras = self._load_fyi_signature_extras()
        full_body = body + extras
        # Fix HTML before sending
        fixed_body = self.fix_html(full_body)
        message = MIMEMultipart('mixed')
        message['to'] = to_email
        message['from'] = Config.SENDER_EMAIL
        message['subject'] = subject
        message['Cc'] = cc_email
        
        # Create both plain text and HTML versions
        alt_part = MIMEMultipart('alternative')
        text_part = MIMEText(fixed_body, 'plain')
        html_part = MIMEText(fixed_body, 'html')
        alt_part.attach(text_part)
        alt_part.attach(html_part)
        message.attach(alt_part)
        
        # Attach PDF if it exists
        if attachment_path and os.path.exists(attachment_path):
            with open(attachment_path, 'rb') as f:
                pdf_part = MIMEApplication(f.read(), _subtype='pdf')
                pdf_part.add_header('Content-Disposition', 'attachment', filename=os.path.basename(attachment_path))
                message.attach(pdf_part)
        
        # Encode the message
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        
        return {'raw': raw_message}
    
    def _load_fyi_signature_extras(self) -> str:
        try:
            with open(Config.SIGNATURE_EXTRAS_FILE, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            return ""
    
    def send_email(self, 
                  to_email: str, 
                  subject: str, 
                  body: str,
                  sender_name: str = "Your Name",
                  attachment_path: str = Config.DEFAULT_ATTACHMENT,
                  cc_email: str = "outreach.fyi@gmail.com") -> Dict:
        """Send email via Gmail API"""
        try:
            message = self.create_email_message(to_email, subject, body, sender_name, attachment_path, cc_email)
            
            # Send the email
            sent_message = self.service.users().messages().send(
                userId='me', body=message
            ).execute()
            
            return {
                'success': True,
                'message_id': sent_message['id'],
                'to_email': to_email,
                'subject': subject
            }
            
        except HttpError as error:
            print(f"Error sending email to {to_email}: {error}")
            return {
                'success': False,
                'error': str(error),
                'to_email': to_email,
                'subject': subject
            }
    
    def send_personalized_emails(self, 
                               companies_with_research: List[Dict],
                               researcher,
                               sender_name: str = "Your Name",
                               dry_run: bool = False,
                               attachment_path: str = Config.DEFAULT_ATTACHMENT,
                               cc_email: str = "outreach.fyi@gmail.com") -> List[Dict]:
        """Send personalized emails to multiple companies and all emails in each company"""
        results = []
        
        for i, company_data in enumerate(companies_with_research):
            emails = company_data.get('emails', [])
            for email in emails:
                print(f"Sending email to {email} ({i+1}/{len(companies_with_research)})")
                # Generate personalized email using the researcher
                email_content = researcher.generate_personalized_email(company_data, sender_name)
                
                if dry_run:
                    # Just print the email content for review
                    print(f"\n--- DRY RUN: Email to {email} ---")
                    print(f"Subject: {email_content['subject']}")
                    print(f"Body:\n{email_content['body']}")
                    print("--- End of email ---\n")
                    
                    results.append({
                        'success': True,
                        'dry_run': True,
                        'to_email': email,
                        'subject': email_content['subject']
                    })
                else:
                    # Actually send the email
                    result = self.send_email(
                        email,
                        email_content['subject'],
                        email_content['body'],
                        sender_name,
                        attachment_path,
                        cc_email
                    )
                    results.append(result)
                    
                    # Add delay to avoid rate limiting
                    import time
                    time.sleep(2)  # 2 second delay between emails
        
        return results
    
    def get_sent_emails_summary(self) -> Dict:
        """Get summary of sent emails"""
        try:
            # Get recent sent messages
            results = self.service.users().messages().list(
                userId='me', labelIds=['SENT'], maxResults=100
            ).execute()
            
            messages = results.get('messages', [])
            
            return {
                'total_sent': len(messages),
                'recent_messages': messages[:10]  # Last 10 sent emails
            }
            
        except HttpError as error:
            print(f"Error getting sent emails summary: {error}")
            return {'error': str(error)} 