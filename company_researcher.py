import groq
import time
from typing import Dict, Optional
from config import Config

class CompanyResearcher:
    def __init__(self):
        if not Config.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        
        self.client = groq.Groq(api_key=Config.GROQ_API_KEY)
        self.model = Config.GROQ_MODEL
        
    def research_company(self, company_name: str) -> Dict:
        """Research a company using Groq API"""
        try:
            # Create research prompt
            prompt = Config.RESEARCH_PROMPT.format(company_name=company_name)
            
            # Call Groq API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a business research assistant. Provide concise, accurate information about companies."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            research_result = response.choices[0].message.content.strip()
            
            # Parse the research result
            parsed_data = self._parse_research_result(research_result, company_name)
            
            return {
                'company_name': company_name,
                'research_summary': research_result,
                'parsed_data': parsed_data,
                'success': True
            }
            
        except Exception as e:
            print(f"Error researching {company_name}: {str(e)}")
            return {
                'company_name': company_name,
                'research_summary': f"Unable to research {company_name}",
                'parsed_data': {
                    'industry': 'Unknown',
                    'target_market': 'Unknown',
                    'company_size': 'Unknown',
                    'recent_news': 'None available'
                },
                'success': False,
                'error': str(e)
            }
    
    def _parse_research_result(self, research_text: str, company_name: str) -> Dict:
        """Parse the research result to extract structured information"""
        # Use Groq to parse the research result into structured data
        parse_prompt = f"""
        Parse the following company research into structured information:
        
        {research_text}
        
        Extract and return ONLY a JSON object with these fields:
        - industry: What industry/sector they operate in
        - target_market: Who their target customers are
        - company_size: Company size (startup, SME, enterprise, etc.)
        - recent_news: Any recent developments or news
        - key_products: Main products or services
        - founded_year: When they were founded (if mentioned)
        
        Return only valid JSON, no other text.
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a data parser. Return only valid JSON."
                    },
                    {
                        "role": "user",
                        "content": parse_prompt
                    }
                ],
                temperature=0.1,
                max_tokens=300
            )
            
            import json
            parsed_json = response.choices[0].message.content.strip()
            # Clean up the response to ensure it's valid JSON
            parsed_json = parsed_json.replace('```json', '').replace('```', '').strip()
            
            return json.loads(parsed_json)
            
        except Exception as e:
            print(f"Error parsing research result for {company_name}: {str(e)}")
            # Return default structure if parsing fails
            return {
                'industry': 'Technology',
                'target_market': 'Businesses',
                'company_size': 'SME',
                'recent_news': 'None available',
                'key_products': 'Software solutions',
                'founded_year': 'Unknown'
            }
    
    def generate_personalized_email(self, company_data: Dict, sender_name: str = "Your Name") -> Dict:
        """Generate a properly formatted personalized email using the two-step process"""
        try:
            # Step 1: Get company information
            company_info = company_data.get('research_summary', '')
            parsed_data = company_data.get('parsed_data', {})
            company_name = company_data['company_name']

            # Step 2: Get the personalized section from Groq
            email_prompt = self._load_email_prompt()
            full_prompt = email_prompt.format(company_info=company_info, company_name=company_name)
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert email writer. Create professional, personalized business emails."
                    },
                    {
                        "role": "user",
                        "content": full_prompt
                    }
                ],
                temperature=0.7,
                max_tokens=800
            )
            personalized_content = response.choices[0].message.content.strip()

            # Post-process: Remove any unwanted introductory lines
            lines = personalized_content.splitlines()
            cleaned_lines = [line for line in lines if not line.strip().lower().startswith("here is") and not line.strip().lower().startswith("this is")]
            personalized_content = '\n'.join(cleaned_lines).strip()

            # Step 3: Load the template and fill in all placeholders
            sample_template = self._load_sample_template()
            contact_name = company_data.get('contact_name', 'there')
            industry_focus = parsed_data.get('industry', 'your industry').lower()
            # Capitalize company name for template
            company_name_cap = company_name[0].upper() + company_name[1:] if company_name else company_name

            body = sample_template.replace('{personalized_content}', personalized_content)
            body = body.replace('{contact_name}', contact_name)
            body = body.replace('{company_name}', company_name_cap)
            body = body.replace('{industry_focus}', industry_focus)
            body = body.replace('{sender_name}', sender_name)

            subject = "Invitation to Collaborate at UnwindFYI'25 – VIT Chennai's Flagship Event"

            return {
                'subject': subject,
                'body': body,
                'success': True
            }

        except Exception as e:
            print(f"Error generating personalized email: {str(e)}")
            # Fallback to simple email
            return {
                'subject': f"Partnership Opportunity with {company_data['company_name']}",
                'body': f"""Dear {company_data.get('contact_name', 'there')},

I hope this email finds you well. I recently came across {company_data['company_name']} and was impressed by your work.

I believe there could be a great opportunity for collaboration between our organizations. Would you be interested in scheduling a brief call to discuss potential partnership opportunities?

Best regards,
{sender_name}""",
                'success': False,
                'error': str(e)
            }
    
    def _load_email_prompt(self) -> str:
        """Load the email prompt from file"""
        try:
            with open(Config.EMAIL_PROMPT_FILE, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            return "Create a professional, personalized email based on the company information provided."
    
    def _load_sample_template(self) -> str:
        """Load the sample email template from file"""
        try:
            with open(Config.SAMPLE_TEMPLATE_FILE, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            return """Subject: Partnership Opportunity with {company_name}

Dear {contact_name},

I hope this email finds you well. I recently came across {company_name} and was impressed by your innovative approach to {industry_focus}.

{personalized_content}

I believe there could be a great opportunity for collaboration between our organizations. Would you be interested in scheduling a brief call to discuss potential partnership opportunities?

Best regards,
{sender_name}"""
    
    def batch_research_companies(self, companies: list, delay: float = 1.0) -> list:
        """Research multiple companies with rate limiting"""
        results = []
        
        for i, company in enumerate(companies):
            print(f"Researching {company['company_name']} ({i+1}/{len(companies)})")
            
            result = self.research_company(company['company_name'])
            results.append(result)
            
            # Add delay to avoid rate limiting
            if i < len(companies) - 1:  # Don't delay after the last one
                time.sleep(delay)
        
        return results 