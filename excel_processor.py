import pandas as pd
import re
from typing import List, Dict, Optional
from config import Config

class ExcelProcessor:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.data = None
        
    def load_excel(self, sheet_name: Optional[str] = None) -> pd.DataFrame:
        """Load Excel file and return DataFrame"""
        try:
            if sheet_name:
                self.data = pd.read_excel(self.file_path, sheet_name=sheet_name)
            else:
                self.data = pd.read_excel(self.file_path)
            return self.data
        except Exception as e:
            raise Exception(f"Error loading Excel file: {str(e)}")
    
    def get_column_names(self) -> List[str]:
        """Get all column names from the Excel file"""
        if self.data is None:
            self.load_excel()
        return list(self.data.columns)
    
    def find_email_column(self, custom_column: Optional[str] = None) -> str:
        """Find the email column in the Excel file"""
        if self.data is None:
            self.load_excel()
            
        if custom_column and custom_column in self.data.columns:
            return custom_column
            
        # Look for common email column names
        email_patterns = ['email', 'e-mail', 'mail', 'contact_email', 'email_address']
        for col in self.data.columns:
            if any(pattern in col.lower() for pattern in email_patterns):
                return col
                
        # If no pattern match, return default
        return Config.DEFAULT_EMAIL_COLUMN
    
    def find_company_column(self, custom_column: Optional[str] = None) -> str:
        """Find the company column in the Excel file"""
        if self.data is None:
            self.load_excel()
            
        if custom_column and custom_column in self.data.columns:
            return custom_column
            
        # Look for common company column names
        company_patterns = ['company', 'organization', 'org', 'firm', 'business']
        for col in self.data.columns:
            if any(pattern in col.lower() for pattern in company_patterns):
                return col
                
        # If no pattern match, return default
        return Config.DEFAULT_COMPANY_COLUMN
    
    def validate_email(self, email: str) -> bool:
        """Validate email format"""
        if pd.isna(email) or not isinstance(email, str):
            return False
            
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(email_pattern, email) is not None
    
    def extract_company_data(self, 
                           email_column: Optional[str] = None,
                           company_column: Optional[str] = None,
                           name_column: Optional[str] = None) -> List[Dict]:
        """Extract company data from Excel file"""
        if self.data is None:
            self.load_excel()
            
        # Find columns
        email_col = self.find_email_column(email_column)
        company_col = self.find_company_column(company_column)
        
        if email_col not in self.data.columns:
            raise ValueError(f"Email column '{email_col}' not found in Excel file")
        if company_col not in self.data.columns:
            raise ValueError(f"Company column '{company_col}' not found in Excel file")
        
        # Extract data
        companies = []
        for index, row in self.data.iterrows():
            email = row[email_col]
            company = row[company_col]
            
            # Split multiple emails (by comma, semicolon, or whitespace)
            if isinstance(email, str):
                email_list = re.split(r'[;,\s]+', email)
                email_list = [e.strip() for e in email_list if self.validate_email(e)]
            else:
                email_list = []
            
            if not email_list:
                print(f"Warning: Invalid email(s) '{email}' at row {index + 2}")
                continue
            
            # Skip if company name is missing
            if pd.isna(company) or not str(company).strip():
                print(f"Warning: Missing company name at row {index + 2}")
                continue
            
            company_data = {
                'emails': email_list,
                'company_name': str(company).strip(),
                'row_index': index + 2  # Excel row number (1-indexed + header)
            }
            
            # Add name if available
            if name_column and name_column in self.data.columns:
                name = row[name_column]
                if not pd.isna(name) and str(name).strip():
                    company_data['contact_name'] = str(name).strip()
            
            companies.append(company_data)
        
        return companies
    
    def get_summary(self) -> Dict:
        """Get summary of the Excel file"""
        if self.data is None:
            self.load_excel()
            
        return {
            'total_rows': len(self.data),
            'columns': list(self.data.columns),
            'file_path': self.file_path
        } 