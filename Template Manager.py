import os
import logging
import yaml
import requests
from pathlib import Path
from typing import Dict, List, Optional, Any, Union
from openapi_core import OpenAPIValidator
from openapi_core.testing import MockRequest
from dataclasses import dataclass, field
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

class TemplateValidationError(Exception):
    """Custom exception for template validation errors."""
    pass

class TemplateManagerError(Exception):
    """Custom exception for template manager operations."""
    pass

@dataclass
class ValidationTemplate:
    """Represents a reusable validation template containing an OpenAPI spec."""
    template_id: str
    name: str
    description: str = ""
    spec_source: str = ""
    spec_content: Optional[Dict[str, Any]] = None
    validator: Optional[OpenAPIValidator] = None

    def load_spec(self, file_path: Optional[str] = None, url: Optional[str] = None) -> bool:
        """
        Loads the OpenAPI specification from a file or URL.

        Args:
            file_path: Local path to the YAML/JSON OpenAPI file.
            url: Remote URL to fetch the OpenAPI specification.

        Returns:
            bool: True if loading was successful, False otherwise.

        Raises:
            TemplateManagerError: If both file_path and url are missing or invalid.
        """
        try:
            if file_path:
                path_obj = Path(file_path)
                if not path_obj.exists():
                    raise FileNotFoundError(f"Spec