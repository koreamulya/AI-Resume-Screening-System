import os
import re
import logging
from pypdf import PdfReader

logger = logging.getLogger(__name__)

def parse_file(file_path: str) -> str:
    """
    Extracts text from a given file path based on its extension (.pdf, .docx, .txt).
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
        
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext == '.pdf':
        text = extract_text_from_pdf(file_path)
    elif ext in ['.docx', '.doc']:
        text = extract_text_from_docx(file_path)
    elif ext == '.txt':
        text = extract_text_from_txt(file_path)
    else:
        raise ValueError(f"Unsupported file format: {ext}")
        
    return clean_text(text)

def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from PDF using pypdf with pdfplumber fallback."""
    text = ""
    try:
        reader = PdfReader(file_path)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception as e:
        logger.error(f"Error parsing PDF with pypdf: {e}")
        
    if not text.strip():
        # Try pdfplumber if available as a fallback
        try:
            import pdfplumber
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    p_text = page.extract_text()
                    if p_text:
                        text += p_text + "\n"
        except ImportError:
            logger.warning("pdfplumber fallback not installed")
        except Exception as e2:
            logger.error(f"pdfplumber failed as well: {e2}")
            
    return text

def extract_text_from_docx(file_path: str) -> str:
    """Extract text from Word DOCX using python-docx."""
    text_list = []
    try:
        import docx
        doc = docx.Document(file_path)
        for p in doc.paragraphs:
            if p.text.strip():
                text_list.append(p.text.strip())
        for table in doc.tables:
            for row in table.rows:
                row_data = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_data:
                    text_list.append(" | ".join(row_data))
    except Exception as e:
        logger.error(f"Error parsing DOCX file: {e}")
        
    return "\n".join(text_list)

def extract_text_from_txt(file_path: str) -> str:
    """Extract text from TXT with multiple encoding fallbacks."""
    encodings = ['utf-8', 'latin-1', 'cp1252']
    for enc in encodings:
        try:
            with open(file_path, 'r', encoding=enc) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError(f"Unable to decode text file {file_path}")

def clean_text(text: str) -> str:
    """Clean and normalize extracted text for NLP processing."""
    if not text:
        return ""
    # Normalize unicode / whitespace
    text = re.sub(r'[\r\t\f]', ' ', text)
    # Replace multiple newlines with single double newline
    text = re.sub(r'\n{3,}', '\n\n', text)
    # Replace multiple spaces with single space
    text = re.sub(r'[ ]{2,}', ' ', text)
    return text.strip()
