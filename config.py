"""Configuration settings for the Databricks Chatbot Application."""

import os
from typing import Optional


def load_env_file(filepath: str = ".env") -> dict:
    """Load environment variables from a file."""
    env_vars = {}
    try:
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        key = key.strip()
                        value = value.strip().strip('"').strip("'")
                        env_vars[key] = value
    except (PermissionError, FileNotFoundError, IOError):
        # If we can't read the .env file, just continue with environment variables
        pass
    return env_vars


class Settings:
    """Application settings."""
    
    def __init__(self):
        """Initialize settings with environment variables and .env file."""
        
        # Load from .env file first (if accessible)
        env_file_vars = load_env_file(".env")
        
        def get_setting(key: str, default: str = "", env_vars: dict = None) -> str:
            """Get setting from environment variables or .env file."""
            if env_vars is None:
                env_vars = env_file_vars
            return os.getenv(key, env_vars.get(key, default))
        
        def get_bool_setting(key: str, default: bool = True, env_vars: dict = None) -> bool:
            """Get boolean setting."""
            value = get_setting(key, str(default).lower(), env_vars)
            return value.lower() in ('true', '1', 'yes', 'on')
        
        def get_int_setting(key: str, default: int = 0, env_vars: dict = None) -> int:
            """Get integer setting."""
            try:
                return int(get_setting(key, str(default), env_vars))
            except ValueError:
                return default
        
        # Databricks Configuration
        # Note: When running in Databricks Apps, DATABRICKS_HOST and DATABRICKS_TOKEN 
        # are automatically provided. Only DATABRICKS_GENIE_SPACE_ID needs to be set.
        self.databricks_host = get_setting("DATABRICKS_HOST", "")
        self.databricks_token = get_setting("DATABRICKS_TOKEN", "")
        self.databricks_genie_space_id = get_setting("DATABRICKS_GENIE_SPACE_ID", "")
        
        # FastAPI Configuration
        self.fastapi_host = get_setting("FASTAPI_HOST", "127.0.0.1")
        self.fastapi_port = get_int_setting("FASTAPI_PORT", 8000)
        self.fastapi_debug = get_bool_setting("FASTAPI_DEBUG", True)
        
        # Dash Configuration
        self.dash_host = get_setting("DASH_HOST", "127.0.0.1")
        self.dash_port = get_int_setting("DASH_PORT", 8050)
        self.dash_debug = get_bool_setting("DASH_DEBUG", True)
        
        # Security
        self.secret_key = get_setting("SECRET_KEY", "your-secret-key-change-this-in-production")
        
        # API Configuration
        self.api_v1_prefix = "/api/v1"
        self.api_timeout = get_int_setting("API_TIMEOUT", 30)


# Global settings instance - create fresh each time if needed
def get_settings():
    """Get fresh settings instance."""
    return Settings()

# Create global instance
settings = Settings()
