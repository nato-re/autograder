"""
JSON schema for configuration validation.
"""

# JSON Schema for configuration validation
CONFIG_SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "description": {"type": "string"},
        "metadata": {"type": "object"},
        "fetch": {
            "type": "object",
            "properties": {
                "type": {"type": "string", "enum": ["classroom", "canvas", "custom"]},
                "temp_dir": {"type": "string"}
            },
            "required": ["type"]
        },
        "evaluate": {
            "type": "object",
            "properties": {
                "type": {"type": "string", "enum": ["gemini", "openai", "anthropic"]},
                "api_key": {"type": "string"},
                "model_name": {"type": "string"},
                "project_type": {"type": "string"},
                "file_filter": {
                    "type": "object",
                    "properties": {
                        "type": {"type": "string", "enum": ["laravel", "ios", "generic"]}
                    }
                },
                "template_path": {"type": "string"}
            },
            "required": ["type"]
        },
        "grade": {
            "type": "object",
            "properties": {
                "type": {"type": "string", "enum": ["csv", "sqlite", "classroom", "composite"]},
                "report_path": {"type": "string"},
                "db_path": {"type": "string"},
                "strategies": {
                    "type": "array",
                    "items": {"type": "object"}
                }
            },
            "required": ["type"]
        }
    },
    "required": ["fetch", "evaluate", "grade"]
}


