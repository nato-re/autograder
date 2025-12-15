"""
File utility functions for archive extraction and file operations.
"""

import os
import re
import shutil
import zipfile
import subprocess
from pathlib import Path
from typing import Optional

# Try to import python-magic for file type detection (optional)
try:
    import magic
    HAS_MAGIC = True
except ImportError:
    HAS_MAGIC = False


def sanitize_filename(filename: str) -> str:
    """Remove or replace problematic characters in filenames"""
    # Replace spaces with underscores
    filename = filename.replace(' ', '_')
    # Remove parentheses and other special characters
    filename = re.sub(r'[:()&<>"|?*]', '', filename)
    # Replace multiple underscores with single underscore
    filename = re.sub(r'_+', '_', filename)
    # Remove leading/trailing underscores
    filename = filename.strip('_')
    return filename


def _check_file_validity(zip_path: str) -> str:
    """Check if file exists, has content, and is a valid archive format"""
    if not os.path.exists(zip_path):
        raise FileNotFoundError(f"Archive file does not exist: {zip_path}")
    
    file_size = os.path.getsize(zip_path)
    if file_size == 0:
        raise ValueError(f"Archive file is empty (0 bytes): {zip_path}")
    
    # Check file signature (magic bytes) to determine actual file type
    try:
        with open(zip_path, 'rb') as f:
            header = f.read(4)
        
        # ZIP file signature: PK\x03\x04 or PK\x05\x06 (empty zip) or PK\x07\x08 (spanned)
        if header[:2] == b'PK':
            return 'zip'
        # RAR file signature: Rar!\x1a\x07 or Rar!\x1a\x07\x00
        elif header[:4] == b'Rar!':
            return 'rar'
        # 7z file signature: 7z\xbc\xaf\x27\x1c
        elif header[:2] == b'7z':
            return '7z'
        else:
            # Try to detect using python-magic if available
            if HAS_MAGIC:
                try:
                    mime = magic.Magic(mime=True)
                    file_type = mime.from_file(zip_path)
                    if 'zip' in file_type or 'archive' in file_type:
                        return 'unknown_archive'
                    else:
                        return 'unknown'
                except Exception:
                    return 'unknown'
            else:
                return 'unknown'
    except Exception as e:
        print(f"Warning: Could not check file signature: {e}")
        return 'unknown'


def unzip_file(zip_path: str, extract_to: str) -> bool:
    """Unzip a file to the specified directory using zipfile module or 7z as fallback"""
    # Validate file first
    try:
        file_type = _check_file_validity(zip_path)
        file_size = os.path.getsize(zip_path)
        print(f"File type detected: {file_type}, size: {file_size} bytes")
        
        if file_type == 'unknown' and file_size < 100:
            raise ValueError(f"File appears to be invalid or too small ({file_size} bytes): {zip_path}")
    except (FileNotFoundError, ValueError) as e:
        raise Exception(f"Invalid archive file: {e}")
    
    # Sanitize the extract_to path
    extract_to = sanitize_filename(extract_to)
    if os.path.exists(extract_to):
        shutil.rmtree(extract_to)
    Path(extract_to).mkdir(parents=True, exist_ok=True)
    
    try:
        # First try with Python's zipfile module
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
        
        print(f"Successfully extracted {zip_path} to {extract_to}")
        return True
    except (zipfile.BadZipFile, zipfile.LargeZipFile) as e:
        print(f"Python zipfile failed: {e}")
        print("Trying with 7z as fallback...")
        
        try:
            # Fallback to 7z command
            result = subprocess.run([
                '7z', 'x', zip_path, f'-o{extract_to}', '-y'
            ], capture_output=True, text=True, check=True)
            
            print(f"Successfully unzipped file to {extract_to} using 7z")
            return True
            
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            if isinstance(e, FileNotFoundError):
                print("7z command not found. Please install p7zip-full package:")
                print("sudo apt-get install p7zip-full")
            else:
                print(f"7z extraction failed: {e}")
                if hasattr(e, 'stderr') and e.stderr:
                    print(f"7z stderr: {e.stderr}")
            
            # Try unrar as last resort if it might be a RAR file
            try:
                result = subprocess.run([
                    'unrar', 'x', zip_path, extract_to, '-y'
                ], capture_output=True, text=True, check=True)
                
                print(f"Successfully extracted file to {extract_to} using unrar")
                return True
            except (subprocess.CalledProcessError, FileNotFoundError) as e:
                if isinstance(e, FileNotFoundError):
                    print("unrar command not found")
                else:
                    print(f"unrar extraction failed: {e}")
                    if hasattr(e, 'stderr') and e.stderr:
                        print(f"unrar stderr: {e.stderr}")
                
                # Provide detailed error message
                file_size = os.path.getsize(zip_path)
                raise Exception(
                    f"Failed to extract archive {zip_path} with any method. "
                    f"File size: {file_size} bytes, detected type: {file_type}. "
                    f"The file may be corrupted, in an unsupported format, or not an archive at all."
                )
    
    except Exception as e:
        raise Exception(f"Failed to extract archive {zip_path}: {e}")

