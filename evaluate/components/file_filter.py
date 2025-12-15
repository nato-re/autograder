"""
File filter strategies for different project types.
"""

from abc import ABC, abstractmethod
from typing import Set, List


class FileFilterStrategy(ABC):
    """Abstract strategy for filtering files in project submissions"""
    
    @abstractmethod
    def get_file_extensions(self) -> Set[str]:
        """
        Get set of file extensions to include in analysis
        
        Returns:
            Set of file extensions (e.g., {'.php', '.swift'})
        """
        pass
    
    @abstractmethod
    def get_exclude_dirs(self) -> Set[str]:
        """
        Get set of directory names to exclude from analysis
        
        Returns:
            Set of directory names to exclude
        """
        pass
    
    @abstractmethod
    def get_priority_extensions(self) -> List[str]:
        """
        Get list of file extensions to prioritize (process first)
        
        Returns:
            List of file extensions in priority order
        """
        pass
    
    def should_exclude_file(self, file_path: str) -> bool:
        """
        Check if a specific file should be excluded
        
        Args:
            file_path: Path to the file
        
        Returns:
            True if file should be excluded, False otherwise
        """
        return False


class LaravelFileFilterStrategy(FileFilterStrategy):
    """File filter strategy for Laravel PHP projects"""
    
    def get_file_extensions(self) -> Set[str]:
        return {'.php', '.blade.php', '.js', '.json', '.md', '.txt', '.env.example', '.sql'}
    
    def get_exclude_dirs(self) -> Set[str]:
        return {
            'app/Http/Controllers/Auth',
            'app/Http/Requests',
            'app/View',
            'vendor', 'node_modules', 'storage', '.git', '.svn', '.idea', '.vscode',
            'bootstrap', 'public', '__MACOSX', '.DS_Store',
            'config', 'package.json', 'package-lock.json',
            'resources/views/layouts', 'resources/views/components', 'resources/views/profile',
            'welcome.blade.php', 'routes/console.php',
            'resources/views/dashboard', 'resources/views/auth', '/resources/js', '/resources/css',
            'app/Http/Controllers/Auth'
        }
    
    def get_priority_extensions(self) -> List[str]:
        return ['.php', '.blade.php']


class IOSFileFilterStrategy(FileFilterStrategy):
    """File filter strategy for iOS/Swift projects"""
    
    def get_file_extensions(self) -> Set[str]:
        return {'.swift', '.m', '.h', '.plist', '.json', '.md', '.txt'}
    
    def get_exclude_dirs(self) -> Set[str]:
        return {
            'DerivedData', 'build', '.build', 'Pods', 'Carthage', 'vendor', 'node_modules',
            '__MACOSX', '.git', '.svn', '.idea', '.vscode', 'xcuserdata'
        }
    
    def get_priority_extensions(self) -> List[str]:
        return ['.swift', '.m', '.h']
    
    def should_exclude_file(self, file_path: str) -> bool:
        """Exclude .xcodeproj bundles"""
        return '.xcodeproj' in file_path


class GenericFileFilterStrategy(FileFilterStrategy):
    """Generic file filter strategy for unknown project types"""
    
    def get_file_extensions(self) -> Set[str]:
        return {'.js', '.json', '.md', '.txt', '.py', '.java', '.cpp', '.c', '.h'}
    
    def get_exclude_dirs(self) -> Set[str]:
        return {
            'node_modules', 'vendor', '.git', '.svn', '.idea', '.vscode',
            '__MACOSX', '.DS_Store', 'build', 'dist', 'target'
        }
    
    def get_priority_extensions(self) -> List[str]:
        return ['.js', '.py', '.java']
