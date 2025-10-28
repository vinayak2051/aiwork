"""Data Cleaning Agent - Cleans and normalizes data"""

from typing import Dict, Any, List
import re
import pandas as pd
from datetime import datetime
from app.agents.base_agent import BaseAgent


class DataCleaningAgent(BaseAgent):
    """Agent for cleaning and normalizing data"""
    
    def __init__(self):
        super().__init__(
            agent_type="data_cleaning",
            description="Cleans, validates, and normalizes data for database storage"
        )
        self.capabilities = [
            "Data validation",
            "Duplicate removal",
            "Format normalization",
            "Missing value handling",
            "Data type conversion"
        ]
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Clean and normalize data
        
        Args:
            input_data: Must contain 'data' (list of records) and optional 'rules'
            
        Returns:
            Cleaned data with statistics
        """
        data = input_data.get("data", [])
        rules = input_data.get("rules", {})
        
        if not data:
            raise ValueError("Data is required for cleaning")
        
        # Convert to DataFrame for easier manipulation
        df = pd.DataFrame(data)
        original_count = len(df)
        
        cleaning_stats = {
            "original_count": original_count,
            "operations": []
        }
        
        # Remove duplicates
        if rules.get("remove_duplicates", True):
            before = len(df)
            df = df.drop_duplicates()
            after = len(df)
            cleaning_stats["operations"].append({
                "operation": "remove_duplicates",
                "removed": before - after
            })
        
        # Handle missing values
        if rules.get("handle_missing", True):
            missing_strategy = rules.get("missing_strategy", "drop")
            before = len(df)
            
            if missing_strategy == "drop":
                df = df.dropna()
            elif missing_strategy == "fill":
                fill_value = rules.get("fill_value", "")
                df = df.fillna(fill_value)
            
            after = len(df)
            cleaning_stats["operations"].append({
                "operation": "handle_missing",
                "strategy": missing_strategy,
                "affected": before - after
            })
        
        # Normalize email addresses
        if "email" in df.columns:
            df["email"] = df["email"].apply(self._normalize_email)
            cleaning_stats["operations"].append({
                "operation": "normalize_email",
                "affected": len(df)
            })
        
        # Normalize phone numbers
        if "phone" in df.columns:
            df["phone"] = df["phone"].apply(self._normalize_phone)
            cleaning_stats["operations"].append({
                "operation": "normalize_phone",
                "affected": len(df)
            })
        
        # Trim whitespace from string columns
        string_columns = df.select_dtypes(include=['object']).columns
        for col in string_columns:
            df[col] = df[col].apply(lambda x: x.strip() if isinstance(x, str) else x)
        
        # Convert to proper data types
        if rules.get("convert_types", True):
            df = self._convert_data_types(df, rules.get("type_mapping", {}))
        
        cleaned_data = df.to_dict('records')
        cleaning_stats["final_count"] = len(cleaned_data)
        cleaning_stats["removed_total"] = original_count - len(cleaned_data)
        
        return {
            "cleaned_data": cleaned_data,
            "statistics": cleaning_stats
        }
    
    def _normalize_email(self, email: Any) -> str:
        """Normalize email address"""
        if not isinstance(email, str):
            return ""
        
        email = email.lower().strip()
        
        # Basic email validation
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if re.match(pattern, email):
            return email
        return ""
    
    def _normalize_phone(self, phone: Any) -> str:
        """Normalize phone number"""
        if not isinstance(phone, str):
            return ""
        
        # Remove all non-digit characters
        digits = re.sub(r'\D', '', phone)
        
        # Format based on length
        if len(digits) == 10:
            return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
        elif len(digits) == 11 and digits[0] == '1':
            return f"+1 ({digits[1:4]}) {digits[4:7]}-{digits[7:]}"
        
        return digits
    
    def _convert_data_types(self, df: pd.DataFrame, type_mapping: Dict[str, str]) -> pd.DataFrame:
        """Convert columns to appropriate data types"""
        for col, dtype in type_mapping.items():
            if col in df.columns:
                try:
                    if dtype == "int":
                        df[col] = pd.to_numeric(df[col], errors='coerce').astype('Int64')
                    elif dtype == "float":
                        df[col] = pd.to_numeric(df[col], errors='coerce')
                    elif dtype == "datetime":
                        df[col] = pd.to_datetime(df[col], errors='coerce')
                    elif dtype == "bool":
                        df[col] = df[col].astype(bool)
                except Exception as e:
                    self.logger.warning(f"Failed to convert {col} to {dtype}: {e}")
        
        return df
