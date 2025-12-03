import logging
from logging.handlers import RotatingFileHandler
from .config import LOG_DIR

def setup_logger():
    """Sets up a rotating file logger for the application."""
    log_file = LOG_DIR / 'redkit.log'
    
    # Create a logger
    logger = logging.getLogger('RedKitLogger')
    logger.setLevel(logging.INFO)
    
    # Create a rotating file handler
    # Rotates when the log file reaches 5MB, keeping 5 backup logs
    handler = RotatingFileHandler(log_file, maxBytes=5*1024*1024, backupCount=5)
    
    # Create a formatter and set it for the handler
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    
    # Add the handler to the logger
    if not logger.handlers:
        logger.addHandler(handler)
        
    return logger
