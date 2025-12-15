"""
Requirements extractor for getting assignment requirements from multiple sources.
"""

import os
import zipfile
from typing import Optional


class RequirementsExtractor:
    """Extracts requirements from various sources"""
    
    def __init__(self):
        self.readme_names = ['README.md', 'readme.md', 'Readme.md', 'README.txt', 'readme.txt']
    
    def extract_requirements(
        self,
        coursework_description: Optional[str] = None,
        zip_file_path: Optional[str] = None,
        extracted_dir: Optional[str] = None
    ) -> str:
        """
        Extract requirements from multiple sources in priority order
        
        Priority:
        1. README.md in student submission (zip or extracted dir)
        2. Coursework description
        3. Default message
        
        Args:
            coursework_description: Requirements from coursework description
            zip_file_path: Path to student submission zip file
            extracted_dir: Path to extracted submission directory
        
        Returns:
            Requirements text
        """
        # Try to get from README in submission
        readme_content = None
        if zip_file_path:
            readme_content = self._extract_readme_from_zip(zip_file_path)
        elif extracted_dir:
            readme_content = self._extract_readme_from_dir(extracted_dir)
        
        if readme_content:
            print("✓ Found requirements in README.md from student submission")
            return readme_content
        
        # Fall back to coursework description
        if coursework_description:
            print("✓ Using requirements from coursework description")
            return coursework_description
        
        # Default fallback
        print("⚠️  No requirements found, using default message")
        return "Please evaluate this project submission based on general coding standards and best practices."
    
    def _extract_readme_from_zip(self, zip_file_path: str) -> Optional[str]:
        """Extract README content from zip file"""
        try:
            with zipfile.ZipFile(zip_file_path, 'r') as zip_ref:
                file_list = zip_ref.namelist()
                
                # Look for README files
                for readme_name in self.readme_names:
                    for file_path in file_list:
                        # Check if file matches README name (case-insensitive)
                        file_basename = os.path.basename(file_path)
                        if file_basename.lower() == readme_name.lower():
                            try:
                                content = zip_ref.read(file_path)
                                text_content = content.decode('utf-8')
                                return text_content
                            except (UnicodeDecodeError, Exception) as e:
                                print(f"Warning: Could not read {file_path}: {e}")
                                continue
        except Exception as e:
            print(f"Warning: Could not extract README from zip: {e}")
        
        return None
    
    def _extract_readme_from_dir(self, directory: str) -> Optional[str]:
        """Extract README content from directory"""
        try:
            # Search recursively for README files
            for root, dirs, files in os.walk(directory):
                for file in files:
                    if file.lower() in [name.lower() for name in self.readme_names]:
                        readme_path = os.path.join(root, file)
                        try:
                            with open(readme_path, 'r', encoding='utf-8') as f:
                                content = f.read()
                                return content
                        except Exception as e:
                            print(f"Warning: Could not read {readme_path}: {e}")
                            continue
        except Exception as e:
            print(f"Warning: Could not search for README in directory: {e}")
        
        return None
