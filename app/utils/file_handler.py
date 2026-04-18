"""
File handling utilities
"""
import os
from pathlib import Path
from app.core.config import settings

class FileHandler:
    """Handle file operations"""
    
    @staticmethod
    def save_uploaded_file(file_path: str, file_content: bytes) -> bool:
        """Save uploaded file to disk"""
        try:
            Path(settings.UPLOAD_DIR).mkdir(exist_ok=True)
            with open(file_path, 'wb') as f:
                f.write(file_content)
            return True
        except Exception as e:
            print(f"Error saving file: {e}")
            return False
    
    @staticmethod
    def delete_file(file_path: str) -> bool:
        """Delete file from disk"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
            return True
        except Exception as e:
            print(f"Error deleting file: {e}")
            return False
    
    @staticmethod
    def read_file(file_path: str) -> str:
        """Read file content"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Error reading file: {e}")
            return ""
