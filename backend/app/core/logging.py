import logging
import json
from datetime import datetime
import uuid
from .config import settings

# Store correlation_id in context
_correlation_id = None

def get_correlation_id():
    """Get current correlation_id"""
    global _correlation_id
    if _correlation_id is None:
        _correlation_id = str(uuid.uuid4())
    return _correlation_id

def set_correlation_id(correlation_id: str):
    """Set correlation_id"""
    global _correlation_id
    _correlation_id = correlation_id

def reset_correlation_id():
    """Reset correlation_id"""
    global _correlation_id
    _correlation_id = None

class StructuredFormatter(logging.Formatter):
    """JSON structured logging formatter"""
    
    def format(self, record):
        log_obj = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "correlation_id": get_correlation_id(),
        }
        
        if record.exc_info:
            log_obj["exception"] = self.formatException(record.exc_info)
        
        return json.dumps(log_obj)

def setup_logging():
    """Configure structured logging"""
    formatter = StructuredFormatter()
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    
    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(settings.LOG_LEVEL)
    root_logger.addHandler(console_handler)
    
    # Set third-party loggers
    logging.getLogger("sqlalchemy").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
