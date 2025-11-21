# 📚 Usage Examples - Multi-Document Parser

## Complete Integration Examples

### Example 1: Basic Document Processing (Standalone Script)

```python
#!/usr/bin/env python3
"""Simple example: Process a single document and generate Excel"""

import os
from pathlib import Path
from dotenv import load_dotenv
from utils.gemini_service import GeminiService
from utils.document_analyzer import DocumentAnalyzer
from utils.excel_generator import ExcelGenerator

# Load configuration
load_dotenv()
api_key = os.getenv('GOOGLE_API_KEY')

# Initialize services
gemini = GeminiService(api_key)
analyzer = DocumentAnalyzer(api_key)
excel_gen = ExcelGenerator()

# Process document
image_path = "bill.jpg"

# Step 1: Analyze document type
print("Analyzing document...")
analysis = analyzer.detect_document_type(image_path)
doc_type = analysis['document_type']
print(f"Detected type: {doc_type}")
print(f"Confidence: {analysis['confidence']:.0%}")

# Step 2: Extract data
print("\nExtracting data...")
document_data = gemini.parse_document(image_path, doc_type)
document_data['source_type'] = doc_type

# Step 3: Generate Excel
print("\nGenerating Excel...")
output_file = "output.xlsx"
excel_gen.create_document_excel(document_data, output_file, doc_type)
print(f"✅ File saved: {output_file}")
```

### Example 2: Batch Processing Multiple Documents

```python
#!/usr/bin/env python3
"""Process multiple documents in batch"""

import os
from pathlib import Path
from glob import glob
from dotenv import load_dotenv
from utils.gemini_service import GeminiService
from utils.document_analyzer import DocumentAnalyzer
from utils.excel_generator import ExcelGenerator

load_dotenv()
api_key = os.getenv('GOOGLE_API_KEY')

gemini = GeminiService(api_key)
analyzer = DocumentAnalyzer(api_key)
excel_gen = ExcelGenerator()

# Find all images in a folder
image_folder = "documents/"
image_files = glob(os.path.join(image_folder, "*.jpg")) + \
              glob(os.path.join(image_folder, "*.png"))

all_documents = []

# Process each document
for idx, image_path in enumerate(image_files, 1):
    print(f"\n[{idx}/{len(image_files)}] Processing: {Path(image_path).name}")
    
    try:
        # Auto-detect and parse
        analysis = analyzer.detect_document_type(image_path)
        doc_type = analysis['document_type']
        
        document_data = gemini.parse_document(image_path, doc_type)
        document_data['source_type'] = doc_type
        document_data['file_name'] = Path(image_path).name
        
        all_documents.append(document_data)
        print(f"✅ Processed: {doc_type}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")

# Generate batch summary
if all_documents:
    output_file = "batch_summary.xlsx"
    excel_gen.create_summary_excel(all_documents, output_file)
    print(f"\n✅ Batch complete: {output_file}")
    print(f"   Total documents: {len(all_documents)}")
```

### Example 3: Process With Custom Handling

```python
#!/usr/bin/env python3
"""Advanced: Process with custom analysis and error handling"""

import os
import json
from dotenv import load_dotenv
from utils.gemini_service import GeminiService
from utils.document_analyzer import DocumentAnalyzer
from utils.text_processor import TextProcessor
from utils.excel_generator import ExcelGenerator

load_dotenv()
api_key = os.getenv('GOOGLE_API_KEY')

class DocumentProcessor:
    """Custom processor with logging and error handling"""
    
    def __init__(self, api_key):
        self.gemini = GeminiService(api_key)
        self.analyzer = DocumentAnalyzer(api_key)
        self.text_processor = TextProcessor()
        self.excel_gen = ExcelGenerator()
        self.results = []
    
    def process_document(self, image_path):
        """Process with full error handling and logging"""
        print(f"\n{'='*60}")
        print(f"Processing: {image_path}")
        print(f"{'='*60}")
        
        try:
            # Step 1: Analysis
            print("\n1️⃣  ANALYZING DOCUMENT...")
            analysis = self.analyzer.detect_document_type(image_path)
            
            # Check quality
            quality_assessment = self.analyzer.get_quality_assessment(analysis)
            print(f"   Quality: {quality_assessment['quality']}")
            print(f"   Processable: {quality_assessment['is_processable']}")
            
            if quality_assessment['issues']:
                print(f"   Issues: {', '.join(quality_assessment['issues'])}")
            
            # Step 2: Extraction
            doc_type = analysis['document_type']
            print(f"\n2️⃣  EXTRACTING DATA ({doc_type})...")
            document_data = self.gemini.parse_document(image_path, doc_type)
            document_data['source_type'] = doc_type
            
            # Step 3: Post-processing
            print(f"\n3️⃣  POST-PROCESSING DATA...")
            
            if doc_type == "handwritten_paragraph":
                # Clean and analyze text
                raw_text = document_data.get('raw_text', '')
                cleaned = self.text_processor.clean_handwritten_text(raw_text)
                document_data['raw_text'] = cleaned
                
                # Validate quality
                quality = self.text_processor.validate_text_quality(cleaned)
                print(f"   Text Quality Score: {quality['quality_score']:.1f}")
                print(f"   Word Count: {quality['word_count']}")
                
            elif doc_type == "handwritten_table":
                # Validate table structure
                if 'rows' in document_data:
                    rows = document_data['rows']
                    print(f"   Rows: {len(rows)}")
                    print(f"   Columns: {len(rows[0]) if rows else 0}")
            
            # Step 4: Export
            print(f"\n4️⃣  GENERATING EXCEL...")
            output_file = f"output_{doc_type}.xlsx"
            success = self.excel_gen.create_document_excel(
                document_data, output_file, doc_type
            )
            
            if success:
                print(f"   ✅ Saved: {output_file}")
            
            # Store result
            self.results.append({
                'file': image_path,
                'type': doc_type,
                'status': 'success',
                'output': output_file
            })
            
            return True
            
        except Exception as e:
            print(f"\n❌ ERROR: {str(e)}")
            self.results.append({
                'file': image_path,
                'error': str(e),
                'status': 'failed'
            })
            return False
    
    def print_summary(self):
        """Print processing summary"""
        print(f"\n{'='*60}")
        print("PROCESSING SUMMARY")
        print(f"{'='*60}")
        
        successful = sum(1 for r in self.results if r['status'] == 'success')
        failed = sum(1 for r in self.results if r['status'] == 'failed')
        
        print(f"Total: {len(self.results)}")
        print(f"Successful: ✅ {successful}")
        print(f"Failed: ❌ {failed}")
        
        if failed > 0:
            print("\nFailed Documents:")
            for result in self.results:
                if result['status'] == 'failed':
                    print(f"  - {result['file']}: {result.get('error', 'Unknown error')}")

# Usage
processor = DocumentProcessor(api_key)

# Process multiple documents
documents = [
    "bills/receipt1.jpg",
    "tables/inventory.jpg", 
    "notes/meeting_notes.jpg"
]

for doc in documents:
    processor.process_document(doc)

# Print summary
processor.print_summary()
```

### Example 4: Extract Specific Data Types

```python
#!/usr/bin/env python3
"""Extract specific elements from documents"""

import os
from dotenv import load_dotenv
from utils.gemini_service import GeminiService
from utils.document_analyzer import DocumentAnalyzer
from utils.text_processor import TextProcessor

load_dotenv()
api_key = os.getenv('GOOGLE_API_KEY')

gemini = GeminiService(api_key)
analyzer = DocumentAnalyzer(api_key)
text_proc = TextProcessor()

# Example 1: Extract dates and amounts from bill
print("Example 1: Extract financial data from bill")
print("-" * 40)

analysis = analyzer.detect_document_type("bill.jpg")
data = gemini.parse_bill_image("bill.jpg")

# Extract amounts
summary = data.get('summary', {})
amounts = text_proc.extract_currency_amounts(str(summary))
print("Currency Amounts Found:")
for amount in amounts:
    print(f"  {amount['currency']} {amount['amount']}")

# Example 2: Extract dates from old document
print("\n\nExample 2: Extract dates from historical document")
print("-" * 40)

data = gemini.parse_old_document("letter_1952.jpg")
content = data.get('content', {}).get('extracted_text', '')
dates = text_proc.extract_dates(content)
print("Dates Found:")
for date in dates:
    print(f"  - {date}")

# Example 3: Structure paragraph into sections
print("\n\nExample 3: Extract paragraph structure")
print("-" * 40)

data = gemini.parse_handwritten_paragraph("essay.jpg")
paragraphs = text_proc.extract_paragraphs(data.get('raw_text', ''))
print(f"Paragraphs: {len(paragraphs)}")
for i, para in enumerate(paragraphs, 1):
    print(f"  [{i}] {para[:80]}...")

# Example 4: Analyze table structure
print("\n\nExample 4: Analyze table structure")
print("-" * 40)

data = gemini.parse_handwritten_table("table.jpg")
analysis = data.get('table_analysis', {})
print(f"Rows: {analysis.get('detected_row_count', '?')}")
print(f"Columns: {analysis.get('detected_column_count', '?')}")
print(f"Has Headers: {analysis.get('has_headers', False)}")
print(f"Quality: {analysis.get('table_quality', '?')}")

# Check data quality
quality = data.get('data_quality', {})
if quality.get('issues'):
    print("Issues Found:")
    for issue in quality['issues']:
        print(f"  - {issue}")
```

## Real-World Scenarios

### Scenario 1: Expense Processing System

```python
def process_receipts_for_reporting(receipts_folder):
    """Process expense receipts and generate report"""
    total_expenses = 0
    expenses_by_category = {}
    
    for receipt_file in Path(receipts_folder).glob("*.jpg"):
        # Process
        analysis = analyzer.detect_document_type(str(receipt_file))
        data = gemini.parse_bill_image(str(receipt_file))
        
        # Extract total
        total = data.get('summary', {}).get('total_amount', 0)
        total_expenses += float(total) if total else 0
        
        # Categorize (by vendor)
        vendor = data.get('vendor_info', {}).get('name', 'Unknown')
        if vendor not in expenses_by_category:
            expenses_by_category[vendor] = 0
        expenses_by_category[vendor] += float(total) if total else 0
    
    # Report
    print(f"Total Expenses: ${total_expenses:.2f}")
    print("\nBy Category:")
    for vendor, amount in expenses_by_category.items():
        print(f"  {vendor}: ${amount:.2f}")
```

### Scenario 2: Document Archive Digitization

```python
def digitize_document_archive(archive_folder):
    """Convert old documents to searchable digital format"""
    for doc_file in Path(archive_folder).glob("*.jpg"):
        # Process with old_document handler
        data = gemini.parse_old_document(str(doc_file))
        
        # Create metadata
        metadata = {
            'original': doc_file.name,
            'date': data.get('document_info', {}).get('estimated_date'),
            'subject': data.get('document_info', {}).get('subject'),
            'condition': data.get('document_characteristics', {}).get('document_condition')
        }
        
        # Save digitized version
        output = Path(archive_folder) / f"digitized_{doc_file.stem}.xlsx"
        excel_gen.create_old_document_excel(data, str(output))
        
        # Save metadata
        metadata_file = output.with_suffix('.json')
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
```

### Scenario 3: Data Collection from Surveys

```python
def collect_survey_responses(survey_images_folder):
    """Extract structured data from handwritten surveys"""
    responses = []
    
    for survey_file in Path(survey_images_folder).glob("*.jpg"):
        # Detect if table or notes
        analysis = analyzer.detect_document_type(str(survey_file))
        
        if analyzer.is_table_document(analysis):
            data = gemini.parse_handwritten_table(str(survey_file))
            # Extract rows as structured data
            rows = data.get('rows', [])
            for row in rows:
                responses.append(dict(enumerate(row)))
        
        else:
            data = gemini.parse_handwritten_paragraph(str(survey_file))
            # Extract as text with metadata
            responses.append({
                'text': data.get('raw_text'),
                'word_count': data.get('metadata', {}).get('total_word_count'),
                'quality': data.get('metadata', {}).get('text_quality')
            })
    
    return responses
```

---

These examples show you how to:
1. ✅ Use the core utilities in standalone scripts
2. ✅ Process documents in batches
3. ✅ Handle errors gracefully
4. ✅ Extract specific data types
5. ✅ Implement real-world workflows
6. ✅ Integrate into larger systems

For more help, see the API documentation in the utility modules!
