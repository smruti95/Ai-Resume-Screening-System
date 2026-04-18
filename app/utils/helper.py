"""
Helper utility functions
"""
from typing import Any, Dict
import json

class HelperUtils:
    """Helper utility functions"""
    
    @staticmethod
    def parse_json_string(json_str: str) -> Dict[str, Any]:
        """Parse JSON string to dictionary"""
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            return {}
    
    @staticmethod
    def convert_to_json_string(data: Dict[str, Any]) -> str:
        """Convert dictionary to JSON string"""
        try:
            return json.dumps(data)
        except Exception:
            return ""
    
    @staticmethod
    def calculate_percentage(value: float, total: float) -> float:
        """Calculate percentage"""
        if total == 0:
            return 0
        return (value / total) * 100
