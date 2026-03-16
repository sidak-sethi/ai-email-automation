#!/usr/bin/env python3
"""
Email Automation Application
Extracts company emails from Excel, researches companies, personalizes emails, and sends via Gmail
"""

import os
import sys
import argparse
from typing import List, Dict
from excel_processor import ExcelProcessor
from company_researcher import CompanyResearcher
from email_sender import EmailSender
from config import Config

class EmailAutomationApp:
    def __init__(self):
        self.excel_processor = None
        self.researcher = None
        self.email_sender = None
        
    def initialize_components(self, excel_file: str):
        """Initialize all components"""
        print("Initializing components...")
        
        # Initialize Excel processor
        self.excel_processor = ExcelProcessor(excel_file)
        
        # Initialize company researcher
        try:
            self.researcher = CompanyResearcher()
            print("✓ Company researcher initialized")
        except Exception as e:
            print(f"✗ Error initializing company researcher: {e}")
            sys.exit(1)
        
        # Initialize email sender
        try:
            self.email_sender = EmailSender()
            print("✓ Email sender initialized")
        except Exception as e:
            print(f"✗ Error initializing email sender: {e}")
            sys.exit(1)
    
    def process_excel_file(self, 
                          email_column: str = None,
                          company_column: str = None,
                          name_column: str = None) -> List[Dict]:
        """Process Excel file and extract company data"""
        print("\n=== Processing Excel File ===")
        
        # Load Excel file
        try:
            self.excel_processor.load_excel()
            summary = self.excel_processor.get_summary()
            print(f"✓ Loaded Excel file: {summary['file_path']}")
            print(f"  - Total rows: {summary['total_rows']}")
            print(f"  - Columns: {', '.join(summary['columns'])}")
        except Exception as e:
            print(f"✗ Error loading Excel file: {e}")
            sys.exit(1)
        
        # Extract company data
        try:
            companies = self.excel_processor.extract_company_data(
                email_column=email_column,
                company_column=company_column,
                name_column=name_column
            )
            print(f"✓ Extracted {len(companies)} valid company records")
            return companies
        except Exception as e:
            print(f"✗ Error extracting company data: {e}")
            sys.exit(1)
    
    def research_companies(self, companies: List[Dict]) -> List[Dict]:
        """Research companies using Groq"""
        print("\n=== Researching Companies ===")
        
        if not companies:
            print("No companies to research")
            return []
        
        # Research companies
        research_results = self.researcher.batch_research_companies(companies)
        
        # Merge research results with company data
        for i, company in enumerate(companies):
            if i < len(research_results):
                research_data = research_results[i]
                companies[i].update(research_data)
        
        print(f"✓ Researched {len(companies)} companies")
        return companies
    
    def send_emails(self, 
                   companies_with_research: List[Dict],
                   sender_name: str = "Your Name",
                   dry_run: bool = False) -> List[Dict]:
        """Send personalized emails"""
        print(f"\n=== {'DRY RUN: ' if dry_run else ''}Sending Emails ===")
        
        if not companies_with_research:
            print("No companies to send emails to")
            return []
        
        # Send emails using the researcher for personalized content
        results = self.email_sender.send_personalized_emails(
            companies_with_research, self.researcher, sender_name, dry_run
        )
        
        # Print summary
        successful = sum(1 for r in results if r.get('success', False))
        failed = len(results) - successful
        
        print(f"\n=== Email Summary ===")
        print(f"✓ Successfully processed: {successful}")
        if failed > 0:
            print(f"✗ Failed: {failed}")
        
        return results
    
    def run_full_automation(self, 
                           excel_file: str,
                           email_column: str = None,
                           company_column: str = None,
                           name_column: str = None,
                           sender_name: str = "Your Name",
                           dry_run: bool = False):
        """Run the complete email automation process"""
        print("🚀 Starting Email Automation Process")
        print("=" * 50)
        
        # Step 1: Initialize components
        self.initialize_components(excel_file)
        
        # Step 2: Process Excel file
        companies = self.process_excel_file(email_column, company_column, name_column)
        
        if not companies:
            print("No valid companies found. Exiting.")
            return
        
        # Step 3: Research companies
        companies_with_research = self.research_companies(companies)
        
        # Step 4: Send emails
        email_results = self.send_emails(companies_with_research, sender_name, dry_run)
        
        print("\n🎉 Email automation process completed!")
        
        # Print final summary
        self.print_final_summary(companies_with_research, email_results)
    
    def print_final_summary(self, companies: List[Dict], email_results: List[Dict]):
        """Print final summary of the automation process"""
        print("\n" + "=" * 50)
        print("📊 FINAL SUMMARY")
        print("=" * 50)
        
        print(f"📁 Excel File: {self.excel_processor.file_path}")
        print(f"🏢 Companies Processed: {len(companies)}")
        print(f"📧 Emails Processed: {len(email_results)}")
        
        # Research success rate
        successful_research = sum(1 for c in companies if c.get('success', False))
        print(f"🔍 Successful Research: {successful_research}/{len(companies)}")
        
        # Email success rate
        successful_emails = sum(1 for r in email_results if r.get('success', False))
        print(f"📤 Successful Emails: {successful_emails}/{len(email_results)}")
        
        if email_results and not any(r.get('dry_run', False) for r in email_results):
            print(f"📈 Success Rate: {(successful_emails/len(email_results)*100):.1f}%")

def main():
    parser = argparse.ArgumentParser(description="Email Automation Application")
    parser.add_argument("excel_file", help="Path to Excel file containing company data")
    parser.add_argument("--email-column", help="Name of email column (auto-detected if not specified)")
    parser.add_argument("--company-column", help="Name of company column (auto-detected if not specified)")
    parser.add_argument("--name-column", help="Name of contact name column (optional)")
    parser.add_argument("--sender-name", default="Your Name", help="Name to use in email signature")
    parser.add_argument("--dry-run", action="store_true", help="Preview emails without sending")
    parser.add_argument("--config", help="Path to .env file (default: .env)")
    
    args = parser.parse_args()
    
    # Check if Excel file exists
    if not os.path.exists(args.excel_file):
        print(f"Error: Excel file '{args.excel_file}' not found")
        sys.exit(1)
    
    # Load environment variables
    if args.config:
        os.environ['ENV_FILE'] = args.config
    
    # Create and run the application
    app = EmailAutomationApp()
    
    try:
        app.run_full_automation(
            excel_file=args.excel_file,
            email_column=args.email_column,
            company_column=args.company_column,
            name_column=args.name_column,
            sender_name=args.sender_name,
            dry_run=args.dry_run
        )
    except KeyboardInterrupt:
        print("\n\n⚠️  Process interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 