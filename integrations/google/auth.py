"""
Google API authentication.
"""

import os
from pathlib import Path
from typing import Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow


# Combined scopes needed for all scripts
SCOPES = [
    "https://www.googleapis.com/auth/classroom.courses",
    "https://www.googleapis.com/auth/classroom.rosters",
    "https://www.googleapis.com/auth/classroom.coursework.students",
    "https://www.googleapis.com/auth/classroom.coursework.me",
    "https://www.googleapis.com/auth/classroom.topics",
    "https://www.googleapis.com/auth/drive"
]


class GoogleAuthenticator:
    """
    Handles Google API authentication.
    """
    
    def __init__(self, token_path: str = 'token.json', credentials_path: str = 'credentials.json'):
        """
        Initialize Google authenticator.
        
        Args:
            token_path: Path to token.json file (relative paths resolved from package dir)
            credentials_path: Path to credentials.json file (relative paths resolved from package dir)
        """
        # Resolve paths relative to package directory if not absolute
        self.token_path = self._resolve_path(token_path)
        self.credentials_path = self._resolve_path(credentials_path)
        self.scopes = SCOPES
    
    @staticmethod
    def _resolve_path(file_path: str) -> str:
        """Resolve relative paths to package directory"""
        if os.path.isabs(file_path):
            return file_path
        
        # Get the package directory (refactor_autograder)
        current_file = os.path.abspath(__file__)
        google_dir = os.path.dirname(current_file)  # integrations/google/
        integrations_dir = os.path.dirname(google_dir)  # integrations/
        package_dir = os.path.dirname(integrations_dir)  # refactor_autograder/
        
        return os.path.join(package_dir, file_path)
    
    def authenticate(self) -> Optional[Credentials]:
        """
        Authenticate and generate token.json with all required scopes.
        
        Returns:
            Credentials object if successful, None otherwise
        """
        creds = None
        
        # Check if token.json exists and is valid
        if os.path.exists(self.token_path):
            creds = Credentials.from_authorized_user_file(self.token_path, self.scopes)
        
        # If there are no valid credentials, let the user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as e:
                    creds = None
            
            if not creds:
                if not os.path.exists(self.credentials_path):
                    raise FileNotFoundError(
                        f"credentials.json not found at {self.credentials_path}. "
                        "Please download it from Google Cloud Console."
                    )
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_path, self.scopes
                )
                creds = flow.run_local_server(port=0)
            
            # Save the credentials for the next run
            with open(self.token_path, 'w') as token:
                token.write(creds.to_json())
        
        return creds

