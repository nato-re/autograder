"""
Prompt builder for creating evaluation prompts.
"""

import os
from typing import Optional


class PromptBuilder:
    """
    Builds prompts for LLM evaluation.
    """
    
    DEFAULT_TEMPLATE = """You are evaluating a student's {project_type} project submission. 

REQUIREMENTS:
{requirements}

TASK:
1. Analyze the provided project files
2. For each requirement listed above, evaluate if it is:
   - Fully implemented (grade: 1)
   - Partially implemented (grade: 0.5)
   - Not implemented (grade: 0)
3. Provide a brief explanation for each requirement's grade

RESPONSE FORMAT (JSON):
{{
  "requirements": [
    {{
      "requirement": "Description of requirement",
      "grade": 1.0,
      "explanation": "Brief explanation of why this grade was given"
    }}
  ],
  "summary": "Overall feedback on the submission"
}}

IMPORTANT: You must respond with valid JSON only. Do not include any text before or after the JSON object."""

    LARAVEL_TEMPLATE = """You are evaluating a student's Laravel PHP project submission. 

REQUIREMENTS:
{requirements}

TASK:
1. Analyze the provided Laravel project files (routes, controllers, models, views, migrations, etc.)
2. For each requirement listed above, evaluate if it is:
   - Fully implemented (grade: 2)
   - Partially implemented (grade: 1)
   - Not implemented (grade: 0)
3. Check for Laravel best practices:
   - Proper use of Eloquent ORM
   - Correct routing structure
   - Proper controller organization
   - Blade template usage
   - Database migrations
   - Validation rules
4. Provide a brief explanation for each requirement's grade
5. Don't include README.md in the summary.
6. Summary must be at least 100 words and must be in Portuguese Brazilian.
7. Ignore simple mistakes like missing semicolons, missing commas, missing an s at the end of a word, etc.
8. Consider that the word task in code is named the entity of the project and it's not a task, like TaskController.php is a controller for the Product entity, like ProductController.php, an so on.

RESPONSE FORMAT (JSON):
{{
  "requirements": [
    {{
      "requirement": "Description of requirement",
      "grade": 1.0,
      "explanation": "Brief explanation of why this grade was given"
    }}
  ],
  "summary": "Overall feedback on the submission"
}}

IMPORTANT: You must respond with valid JSON only. Do not include any text before or after the JSON object."""

    def __init__(self, project_type: str = "project", template_path: Optional[str] = None):
        """
        Initialize prompt builder.
        
        Args:
            project_type: Type of project (e.g., "Laravel", "iOS")
            template_path: Optional path to custom template file
        """
        self.project_type = project_type
        self.template_path = template_path
        self._cached_template = None
    
    def build(self, requirements: str, source_code: str, custom_template: Optional[str] = None) -> str:
        """
        Build a complete prompt from requirements and source code.
        
        Args:
            requirements: Requirements text
            source_code: Formatted source code
            custom_template: Optional custom template to use
        
        Returns:
            Complete prompt string
        """
        if custom_template:
            template = custom_template
        else:
            template = self._load_template()
        
        # Format template with requirements
        prompt = template.format(requirements=requirements, project_type=self.project_type)
        
        # Append source code
        prompt = f"{prompt}\n\n{'='*60}\nSTUDENT SUBMISSION SOURCE CODE:\n{'='*60}\n{source_code}"
        
        return prompt
    
    def _load_template(self) -> str:
        """Load prompt template from various sources"""
        # Try to load from custom file first
        if self.template_path and os.path.exists(self.template_path):
            if self._cached_template is None:
                try:
                    with open(self.template_path, 'r', encoding='utf-8') as f:
                        self._cached_template = f.read()
                    print(f"✓ Loaded custom prompt template from {self.template_path}")
                except Exception as e:
                    print(f"Warning: Could not load template from {self.template_path}: {e}")
            
            if self._cached_template:
                return self._cached_template
        
        # Use project-specific template
        if self.project_type.lower() == "laravel":
            print("✓ Using Laravel-specific prompt template")
            return self.LARAVEL_TEMPLATE
        
        # Use default template
        print("✓ Using default prompt template")
        return self.DEFAULT_TEMPLATE
