import os
from werkzeug.utils import secure_filename
import magic
import hashlib
from datetime import datetime

def calculate_tax(data):
    """
    Calculates tax based on user input.
    Example: data = {"income": 500000, "deductions": 100000}
    """
    income = data.get("income", 0)
    deductions = data.get("deductions", 0)

    taxable_income = max(0, income - deductions)

    # Calculate tax based on income slabs for FY 2024-25
    if taxable_income <= 250000:
        tax = 0
    elif taxable_income <= 500000:
        tax = 0.05 * (taxable_income - 250000)
    elif taxable_income <= 1000000:
        tax = 12500 + 0.20 * (taxable_income - 500000)
    else:
        tax = 112500 + 0.30 * (taxable_income - 1000000)
    
    # Add Health & Education Cess (4%)
    cess = tax * 0.04
    total_tax = tax + cess
    
    return {
        "taxable_income": taxable_income,
        "tax_before_cess": tax,
        "cess": cess,
        "total_tax": total_tax
    }

def get_file_hash(file_path):
    """Generate SHA-256 hash of file contents"""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()

def validate_file_type(file_path):
    """Validate file type using magic numbers"""
    try:
        mime = magic.Magic(mime=True)
        file_type = mime.from_file(file_path)
        allowed_types = [
            'application/pdf',
            'image/jpeg',
            'image/png'
        ]
        return file_type in allowed_types
    except Exception as e:
        # Fallback to extension-based validation if python-magic fails
        ext = os.path.splitext(file_path)[1].lower()
        allowed_extensions = ['.pdf', '.jpg', '.jpeg', '.png']
        return ext in allowed_extensions

def generate_unique_filename(original_filename, user_id):
    """Generate unique filename using timestamp and user_id"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    secure_name = secure_filename(original_filename)
    name, ext = os.path.splitext(secure_name)
    return f"{name}_{timestamp}_{user_id}{ext}"

class DocumentValidator:
    @staticmethod
    def validate_document(file_path, max_size_mb=5):
        """Validate document size and type"""
        # Check if file exists
        if not os.path.exists(file_path):
            return False, "File does not exist"
            
        # Check file size
        file_size = os.path.getsize(file_path) / (1024 * 1024)  # Convert to MB
        if file_size > max_size_mb:
            return False, f"File size exceeds maximum limit of {max_size_mb}MB"
        
        # Check file type
        if not validate_file_type(file_path):
            return False, "Invalid file type"
        
        return True, "File is valid"