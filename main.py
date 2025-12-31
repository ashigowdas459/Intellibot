import re
import random
import time
from datetime import datetime

class IntelligentOCR_Engine:
    def __init__(self):
        self.confidence_threshold = 0.85
        # Pre-defined patterns to find data in messy text
        self.patterns = {
            "invoice_id": r"INV-\d{4,6}",
            "date": r"\d{4}-\d{2}-\d{2}",
            "email": r"[\w\.-]+@[\w\.-]+",
            "amount": r"\$\d{1,3}(?:,\d{3})*(?:\.\d{2})?"
        }

    def simulate_scan_document(self, file_name):
        """Simulates scanning a PDF/Image file."""
        print(f"\n👁️  [OCR] Scanning document: {file_name}...")
        time.sleep(1) # Simulate scanning time
        
        # Simulate text extracted from a messy invoice
        # In a real project, Tesseract OCR would produce this string
        simulated_raw_text = f"""
            INVOICE DOCUMENT
            ----------------
            Vendor:  TechSolutions Inc.
            Ref No:  {random.choice(['INV-10234', 'INV-59421', 'INV-0002'])}
            Date:    2025-{random.randint(1,12):02d}-{random.randint(1,28):02d}
            Contact: support@techsolutions.com
            
            Description: Cloud Server Maintenance
            Total Due: ${random.randint(100, 10000)}.00
            
            Thank you for your business.
        """
        
        # Simulate OCR noise (errors in reading)
        if random.random() > 0.9:
            print("   ⚠️  [OCR] Warning: Document is blurry. Low confidence.")
            self.confidence_threshold = 0.4
        else:
            self.confidence_threshold = 0.95
            
        print("   ✅ [OCR] Text extraction complete.")
        return simulated_raw_text

    def extract_field(self, field_name, text):
        """Uses Regex to find specific data in raw text."""
        print(f"   🔍 [AI] Analyzing text for field: '{field_name}'...")
        pattern = self.patterns.get(field_name)
        
        if not pattern:
            return None
            
        match = re.search(pattern, text)
        if match:
            value = match.group()
            print(f"      -> Found: {value}")
            return value
        else:
            print(f"      -> Not Found.")
            return None

    def validate_data(self, extracted_data):
        """Checks if the data makes sense (AI Logic)."""
        print("\n🧠 [AI] Validating extracted data...")
        time.sleep(0.5)
        
        # Check 1: Is the invoice number valid?
        if not extracted_data.get('invoice_id'):
            print("   ❌ Validation Failed: Missing Invoice ID.")
            return False
            
        # Check 2: Parse amount to float
        amount_str = extracted_data.get('amount', '$0').replace('$', '').replace(',', '')
        try:
            amount = float(amount_str)
            extracted_data['amount_float'] = amount
        except ValueError:
            print("   ❌ Validation Failed: Invalid Amount format.")
            return False
            
        # Check 3: Check confidence
        if self.confidence_threshold < 0.6:
            print("   ⚠️  Validation Warning: Low OCR Confidence. Manual Review required.")
            extracted_data['status'] = "Review"
        else:
            extracted_data['status'] = "Verified"
            
        print("   ✅ Data Validation Successful.")
        return True

    def process_document(self, file_name):
        """Main pipeline for Person 1."""
        raw_text = self.simulate_scan_document(file_name)
        
        data = {
            "invoice_id": self.extract_field("invoice_id", raw_text),
            "date": self.extract_field("date", raw_text),
            "vendor_email": self.extract_field("email", raw_text),
            "amount": self.extract_field("amount", raw_text)
        }
        
        if self.validate_data(data):
            return data
        else:
            return None
