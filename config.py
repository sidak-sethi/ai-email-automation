import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    # Groq API Configuration
    GROQ_API_KEY = os.getenv('GROQ_API_KEY')
    GROQ_MODEL = "llama3-8b-8192"  # or "mixtral-8x7b-32768" for better performance
    
    # Gmail API Configuration
    GMAIL_CREDENTIALS_FILE = os.getenv('GMAIL_CREDENTIALS_FILE', 'credentials.json')
    GMAIL_TOKEN_FILE = os.getenv('GMAIL_TOKEN_FILE', 'token.json')
    GMAIL_SCOPES = ['https://www.googleapis.com/auth/gmail.send']
    
    # Path Configuration
    ASSETS_DIR = "assets"
    IMAGES_DIR = os.path.join(ASSETS_DIR, "images")
    PDFS_DIR = os.path.join(ASSETS_DIR, "pdfs")
    DATA_DIR = "data"
    COMPANIES_DIR = os.path.join(DATA_DIR, "companies")
    TEMPLATES_DIR = "templates"
    
    DEFAULT_ATTACHMENT = os.path.join(PDFS_DIR, "attachment.pdf")
    EMAIL_PROMPT_FILE = os.path.join(TEMPLATES_DIR, "email_prompt.txt")
    SAMPLE_TEMPLATE_FILE = os.path.join(TEMPLATES_DIR, "sample_email_template.txt")
    SIGNATURE_EXTRAS_FILE = os.path.join(TEMPLATES_DIR, "fyi_signature_extras.html")
    
    # Email Configuration
    SENDER_EMAIL = os.getenv('SENDER_EMAIL')
    EMAIL_SUBJECT_TEMPLATE = "Partnership Opportunity with {company_name}"
    
    # Excel Configuration
    DEFAULT_EMAIL_COLUMN = "Email"
    DEFAULT_COMPANY_COLUMN = "Company"
    
    # Company Research Configuration
    RESEARCH_PROMPT = """
    Research the following company and provide a brief summary (2-3 sentences) about:
    1. What they do (industry, products/services)
    2. Their target market
    3. Company size (if available)
    4. Any recent news or developments
    
    Company: {company_name}
    """
    
    # Email Personalization Configuration
    EMAIL_TEMPLATE = """
    Subject: Partnership Opportunity with {company_name}

    Dear {contact_name},

    I hope this email finds you well. I recently came across {company_name} and was impressed by your work in {industry_focus}.

    {company_context}

    I believe there could be a great opportunity for collaboration between our organizations. {personalized_reason}

    Would you be interested in scheduling a brief call to discuss potential partnership opportunities?

    Best regards,
    {sender_name}
    """ 