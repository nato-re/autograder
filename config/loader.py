"""
Configuration loader for multiple formats (Python, JSON, YAML, TOML).
"""

import os
import json
from typing import Optional, Dict, Any, Union
from .base import GradingConfig
from ..utils.errors import ConfigurationError
from ..utils.logger import get_logger

logger = get_logger(__name__)

# Try to import optional dependencies
try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False

try:
    import toml
    HAS_TOML = True
except ImportError:
    HAS_TOML = False


class ConfigLoader:
    """
    Loader for grading configurations from various formats.
    """
    
    @staticmethod
    def from_file(file_path: str) -> GradingConfig:
        """
        Load configuration from file.
        
        Supports:
        - Python files (.py) - must define a GradingConfig instance
        - JSON files (.json)
        - YAML files (.yaml, .yml)
        - TOML files (.toml)
        
        Args:
            file_path: Path to configuration file (relative paths resolved from package dir)
        
        Returns:
            GradingConfig instance
        
        Raises:
            ConfigurationError if file cannot be loaded
        """
        # Resolve path relative to package directory if not absolute
        if not os.path.isabs(file_path):
            # Get the package directory (refactor_autograder)
            current_file = os.path.abspath(__file__)
            config_dir = os.path.dirname(current_file)  # config/
            package_dir = os.path.dirname(config_dir)   # refactor_autograder/
            file_path = os.path.join(package_dir, file_path)
        
        if not os.path.exists(file_path):
            raise ConfigurationError(f"Configuration file not found: {file_path}")
        
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.py':
            return ConfigLoader._load_from_python(file_path)
        elif ext == '.json':
            return ConfigLoader._load_from_json(file_path)
        elif ext in ('.yaml', '.yml'):
            if not HAS_YAML:
                raise ConfigurationError("YAML support requires PyYAML. Install with: pip install pyyaml")
            return ConfigLoader._load_from_yaml(file_path)
        elif ext == '.toml':
            if not HAS_TOML:
                raise ConfigurationError("TOML support requires tomli. Install with: pip install tomli")
            return ConfigLoader._load_from_toml(file_path)
        else:
            raise ConfigurationError(f"Unsupported file format: {ext}")
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> GradingConfig:
        """
        Load configuration from dictionary.
        
        Args:
            data: Dictionary with configuration data
        
        Returns:
            GradingConfig instance
        
        Raises:
            ConfigurationError if configuration is invalid
        """
        return ConfigLoader._create_config_from_dict(data)
    
    @staticmethod
    def _load_from_python(file_path: str) -> GradingConfig:
        """Load configuration from Python file"""
        import importlib.util
        
        spec = importlib.util.spec_from_file_location("config_module", file_path)
        if spec is None or spec.loader is None:
            raise ConfigurationError(f"Could not load Python config file: {file_path}")
        
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        # Look for GradingConfig instance or class
        if hasattr(module, 'config') and isinstance(module.config, GradingConfig):
            return module.config
        elif hasattr(module, 'GradingConfig'):
            config_class = getattr(module, 'GradingConfig')
            if isinstance(config_class, type) and issubclass(config_class, GradingConfig):
                # Try to instantiate
                return config_class()
        
        raise ConfigurationError(
            f"Python config file must define 'config' (GradingConfig instance) "
            f"or 'GradingConfig' (GradingConfig class), found in {file_path}"
        )
    
    @staticmethod
    def _load_from_json(file_path: str) -> GradingConfig:
        """Load configuration from JSON file"""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return ConfigLoader._create_config_from_dict(data)
    
    @staticmethod
    def _load_from_yaml(file_path: str) -> GradingConfig:
        """Load configuration from YAML file"""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        return ConfigLoader._create_config_from_dict(data)
    
    @staticmethod
    def _load_from_toml(file_path: str) -> GradingConfig:
        """Load configuration from TOML file"""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = toml.load(f)
        return ConfigLoader._create_config_from_dict(data)
    
    @staticmethod
    def _create_config_from_dict(data: Dict[str, Any]) -> GradingConfig:
        """
        Create GradingConfig from dictionary.
        
        This uses factory methods to instantiate strategies based on type names.
        """
        from ..fetch import ClassroomFetchStrategy
        from ..evaluate import GeminiEvaluateStrategy
        from ..grade import CSVGradeStrategy, SQLiteGradeStrategy, ClassroomGradeStrategy, CompositeGradeStrategy
        from ..evaluate.components import LaravelFileFilterStrategy, IOSFileFilterStrategy, GenericFileFilterStrategy
        
        # Parse fetch strategy
        fetch_data = data.get('fetch', {})
        fetch_strategy = ConfigLoader._create_fetch_strategy(fetch_data)
        
        # Parse evaluate strategy
        evaluate_data = data.get('evaluate', {})
        evaluate_strategy = ConfigLoader._create_evaluate_strategy(evaluate_data)
        
        # Parse grade strategy
        grade_data = data.get('grade', {})
        grade_strategy = ConfigLoader._create_grade_strategy(grade_data)
        
        # Create config
        config = GradingConfig(
            fetch_strategy=fetch_strategy,
            evaluate_strategy=evaluate_strategy,
            grade_strategy=grade_strategy,
            name=data.get('name'),
            description=data.get('description'),
            metadata=data.get('metadata', {})
        )
        
        config.validate()
        return config
    
    @staticmethod
    def _create_fetch_strategy(data: Dict[str, Any]):
        """Create fetch strategy from dictionary"""
        from ..fetch import ClassroomFetchStrategy
        
        strategy_type = data.get('type', 'classroom')
        
        if strategy_type == 'classroom':
            return ClassroomFetchStrategy(
                temp_dir=data.get('temp_dir')
            )
        else:
            raise ConfigurationError(f"Unknown fetch strategy type: {strategy_type}")
    
    @staticmethod
    def _create_evaluate_strategy(data: Dict[str, Any]):
        """Create evaluate strategy from dictionary"""
        from ..evaluate import GeminiEvaluateStrategy
        from ..evaluate.components import LaravelFileFilterStrategy, IOSFileFilterStrategy, GenericFileFilterStrategy
        
        strategy_type = data.get('type', 'gemini')
        
        if strategy_type == 'gemini':
            # Parse file filter
            file_filter_type = data.get('file_filter', {}).get('type', 'laravel')
            if file_filter_type == 'laravel':
                file_filter = LaravelFileFilterStrategy()
            elif file_filter_type == 'ios':
                file_filter = IOSFileFilterStrategy()
            else:
                file_filter = GenericFileFilterStrategy()
            
            return GeminiEvaluateStrategy(
                api_key=data.get('api_key'),
                model_name=data.get('model_name'),
                project_type=data.get('project_type', 'Laravel'),
                file_filter=file_filter,
                template_path=data.get('template_path')
            )
        else:
            raise ConfigurationError(f"Unknown evaluate strategy type: {strategy_type}")
    
    @staticmethod
    def _create_grade_strategy(data: Dict[str, Any]):
        """Create grade strategy from dictionary"""
        from ..grade import CSVGradeStrategy, SQLiteGradeStrategy, ClassroomGradeStrategy, CompositeGradeStrategy
        
        strategy_type = data.get('type', 'csv')
        
        if strategy_type == 'csv':
            return CSVGradeStrategy(
                report_path=data.get('report_path', 'reports/autograder_grading.csv')
            )
        elif strategy_type == 'sqlite':
            return SQLiteGradeStrategy(
                db_path=data.get('db_path', 'database.sqlite')
            )
        elif strategy_type == 'classroom':
            return ClassroomGradeStrategy()
        elif strategy_type == 'composite':
            strategies_data = data.get('strategies', [])
            strategies = [
                ConfigLoader._create_grade_strategy(s) for s in strategies_data
            ]
            return CompositeGradeStrategy(strategies)
        else:
            raise ConfigurationError(f"Unknown grade strategy type: {strategy_type}")


