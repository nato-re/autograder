"""
Google Gemini API service integration.
"""

import os
import json
import time
import re
import zipfile
from typing import Dict, Any, Optional, Tuple, List
from dotenv import load_dotenv
from google import genai
from google.genai import types

from ...evaluate.components import FileFilterStrategy, RequirementsExtractor, PromptBuilder
from ...utils.logger import get_logger

logger = get_logger(__name__)


class GeminiService:
    """
    Service for interacting with Gemini API to grade student submissions.
    
    Self-contained implementation using internal components.
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
        template_path: Optional[str] = None,
        project_type: str = "iOS",
        file_filter_strategy: Optional[FileFilterStrategy] = None,
        requirements_extractor: Optional[RequirementsExtractor] = None,
        prompt_builder: Optional[PromptBuilder] = None
    ):
        """
        Initialize Gemini service.
        
        Args:
            api_key: Gemini API key (if None, loads from .env)
            model_name: Gemini model name (if None, loads from .env)
            template_path: Optional path to custom prompt template file
            project_type: Type of project (e.g., "iOS", "Laravel", "project")
            file_filter_strategy: Optional file filter strategy (auto-selected if None)
            requirements_extractor: Optional requirements extractor (creates new if None)
            prompt_builder: Optional prompt builder (creates new if None)
        """
        load_dotenv()
        
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        self.model_name = model_name or os.getenv('GEMINI_MODEL', 'gemini-2.0-flash-exp')
        self.project_type = project_type
        
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables or .env file")
        
        # Initialize file filter strategy
        if file_filter_strategy:
            self.file_filter = file_filter_strategy
        else:
            from ...evaluate.components.file_filter import (
                LaravelFileFilterStrategy,
                IOSFileFilterStrategy,
                GenericFileFilterStrategy
            )
            if project_type.lower() == "ios":
                self.file_filter = IOSFileFilterStrategy()
            elif project_type.lower() == "laravel":
                self.file_filter = LaravelFileFilterStrategy()
            else:
                self.file_filter = GenericFileFilterStrategy()
        
        # Initialize components
        self.requirements_extractor = requirements_extractor or RequirementsExtractor()
        self.prompt_builder = prompt_builder or PromptBuilder(project_type=project_type, template_path=template_path)
        
        # Configure the API
        try:
            self.client = genai.Client(api_key=self.api_key)
        except Exception as e:
            raise ValueError(f"Failed to configure Gemini API. Please check your API key: {e}")
    
    def grade_submission(
        self,
        zip_file_path: str,
        coursework_description: Optional[str] = None,
        extracted_dir: Optional[str] = None,
        custom_template: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Grade a student submission using Gemini API.
        
        Args:
            zip_file_path: Path to the zip file
            coursework_description: Optional coursework description/requirements
            extracted_dir: Optional path to extracted submission directory
            custom_template: Optional custom prompt template
        
        Returns:
            Dictionary with 'grade' (sum of requirement grades) and 'grade_explanation'
        """
        logger.info(f"Grading {self.project_type} submission with Gemini API (model: {self.model_name})")
        
        try:
            # Extract requirements
            requirements = self.requirements_extractor.extract_requirements(
                coursework_description=coursework_description,
                zip_file_path=zip_file_path,
                extracted_dir=extracted_dir
            )
            
            # Extract and read source files from zip
            logger.info(f"Extracting {self.project_type} source code from zip file...")
            source_code, files_included = self._extract_source_files(zip_file_path)
            
            if not source_code:
                raise Exception("No source code files found in zip archive")
            
            logger.info(f"Extracted {len(source_code)} characters of source code from {len(files_included)} file(s)")
            
            # Build prompt
            prompt = self.prompt_builder.build(requirements, source_code, custom_template)
            
            # Call Gemini API
            logger.info("Sending request to Gemini API...")
            contents = [types.Part.from_text(text=prompt)]
            response = self._call_gemini_api(contents)
            
            # Parse response
            result = self._parse_response(response)
            
            # Calculate grade
            return self._calculate_grade(result)
        
        except Exception as e:
            error_msg = str(e)
            if "API key" in error_msg or "API_KEY" in error_msg or "expired" in error_msg.lower():
                raise Exception(f"Gemini API key error: {error_msg}")
            raise
    
    def _extract_source_files(self, zip_file_path: str, max_size_mb: int = 2) -> Tuple[str, List[str]]:
        """Extract zip file and read source code files."""
        source_text = []
        files_included = []
        total_size = 0
        max_size_bytes = max_size_mb * 1024 * 1024
        
        code_extensions = self.file_filter.get_file_extensions()
        exclude_dirs = self.file_filter.get_exclude_dirs()
        priority_extensions = self.file_filter.get_priority_extensions()
        
        try:
            with zipfile.ZipFile(zip_file_path, 'r') as zip_ref:
                file_list = zip_ref.namelist()
                
                sorted_files = sorted(file_list, key=lambda x: (
                    not any(x.endswith(ext) for ext in priority_extensions),
                    x
                ))
                sorted_files = [f.replace('\\', '/') for f in sorted_files]
                exclude_dirs = [d.replace('\\', '/') for d in exclude_dirs]
                
                filtered_files = [f for f in sorted_files if not any(excluded_dir in f for excluded_dir in exclude_dirs)]
                
                for file_path in filtered_files:
                    if file_path.endswith('/') or '__MACOSX' in file_path or '.DS_Store' in file_path:
                        continue
                    
                    path_parts = file_path.split('/')
                    if any(excluded in path_parts for excluded in exclude_dirs):
                        continue
                    
                    if self.file_filter.should_exclude_file(file_path):
                        continue
                    
                    if not any(file_path.lower().endswith(ext) for ext in code_extensions):
                        continue
                    
                    try:
                        file_info = zip_ref.getinfo(file_path)
                        file_size = file_info.file_size
                        
                        if total_size + file_size > max_size_bytes:
                            logger.warning(f"Skipping {file_path} (would exceed size limit)")
                            continue
                        
                        content = zip_ref.read(file_path)
                        
                        try:
                            text_content = content.decode('utf-8')
                        except UnicodeDecodeError:
                            try:
                                text_content = content.decode('latin-1')
                            except:
                                logger.warning(f"Skipping {file_path} (binary file)")
                                continue
                        
                        source_text.append(f"\n{'='*60}\nFile: {file_path}\n{'='*60}\n{text_content}")
                        files_included.append(file_path)
                        total_size += file_size
                    
                    except Exception as e:
                        logger.warning(f"Could not read {file_path}: {e}")
                        continue
            
            return "\n".join(source_text), files_included
        
        except Exception as e:
            raise Exception(f"Failed to extract source files from zip: {e}")
    
    def _get_grading_schema(self) -> Dict[str, Any]:
        """Get the JSON schema for grading response."""
        return {
            "type": "object",
            "properties": {
                "requirements": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "requirement": {"type": "string"},
                            "grade": {"type": "number"},
                            "explanation": {"type": "string"}
                        },
                        "required": ["requirement", "grade", "explanation"]
                    }
                },
                "summary": {"type": "string"}
            },
            "required": ["requirements"]
        }
    
    def _call_gemini_api(self, contents: List[Any], max_retries: int = 3) -> Any:
        """Call Gemini API with retry logic."""
        grading_response_schema = self._get_grading_schema()
        retry_count = 0
        response = None
        
        while retry_count <= max_retries:
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_json_schema=grading_response_schema
                    )
                )
                break
            
            except Exception as model_error:
                error_str = str(model_error)
                
                if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str or "quota" in error_str.lower():
                    retry_delay = 60
                    retry_match = re.search(r'retry in ([\d.]+)s', error_str, re.IGNORECASE)
                    if retry_match:
                        retry_delay = max(int(float(retry_match.group(1))), 10)
                    
                    if retry_count < max_retries:
                        retry_count += 1
                        logger.warning(f"Rate limit exceeded. Waiting {retry_delay} seconds before retry {retry_count}/{max_retries}...")
                        time.sleep(retry_delay)
                        continue
                    else:
                        raise Exception(f"Rate limit exceeded after {max_retries} retries.")
                else:
                    raise
        
        if response is None:
            raise Exception("Failed to get response from Gemini API after retries")
        
        return response
    
    def _parse_response(self, response: Any) -> Dict[str, Any]:
        """Parse the Gemini API response into a dictionary."""
        response_text = ""
        if response.candidates and len(response.candidates) > 0:
            if response.candidates[0].content and response.candidates[0].content.parts:
                response_text = response.candidates[0].content.parts[0].text.strip() if response.candidates[0].content.parts[0].text else ""
            else:
                raise Exception("No content in response")
        else:
            raise Exception("No candidates in response")
        
        result: Dict[str, Any] = {}
        try:
            if hasattr(response, 'parsed') and response.parsed is not None:
                parsed_data = response.parsed
                if isinstance(parsed_data, dict):
                    result = parsed_data
                elif hasattr(parsed_data, 'model_dump'):
                    result = parsed_data.model_dump()
                elif hasattr(parsed_data, 'dict'):
                    result = parsed_data.dict()
                elif hasattr(parsed_data, '__dict__'):
                    result = parsed_data.__dict__
                else:
                    try:
                        result = json.loads(json.dumps(parsed_data, default=str))
                    except:
                        result = {}
            else:
                if response_text:
                    json_text = response_text
                    if json_text.startswith('```json'):
                        json_text = json_text[7:]
                    if json_text.startswith('```'):
                        json_text = json_text[3:]
                    if json_text.endswith('```'):
                        json_text = json_text[:-3]
                    json_text = json_text.strip()
                    result = json.loads(json_text)
                else:
                    raise Exception("No response text or parsed data available")
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON response: {e}")
            raise Exception(f"Failed to parse Gemini response as JSON: {e}")
        except (AttributeError, TypeError) as e:
            if response_text:
                try:
                    result = json.loads(response_text)
                except json.JSONDecodeError:
                    raise Exception(f"No response data available and could not parse text: {e}")
            else:
                raise Exception(f"No response data available: {e}")
        
        if not isinstance(result, dict):
            result = {}
        
        return result
    
    def _calculate_grade(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate final grade and format explanations."""
        total_grade = 0.0
        explanations = []
        
        if result and result.get('requirements'):
            for req in result['requirements']:
                grade = float(req.get('grade', 0))
                total_grade += grade
                requirement_text = req.get('requirement', 'Unknown requirement')
                explanation = req.get('explanation', 'No explanation provided')
                explanations.append(f"{requirement_text}: {explanation} (Grade: {grade})")
        
        if 'summary' in result and result.get('summary'):
            explanations.append(f"\nSummary: {result['summary']}")
        
        grade_explanation = "\n".join(explanations)
        
        logger.info(f"Grading complete. Total grade: {total_grade}")
        
        return {
            'grade': total_grade,
            'grade_explanation': grade_explanation,
            'raw_response': result
        }

