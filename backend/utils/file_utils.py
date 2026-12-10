import logging
import sys
import os
from typing import Any, Callable, Dict, Optional, Tuple, TypeVar

#It creates ATS_Project/backend/logs
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')

os.makedirs(LOG_DIR, exist_ok=True)  # Without exist_ok=True, Python may raise FileExistsError if the directory already exists.

# A logger is an object responsible for recording messages.
logger = logging.getLogger('ats_resume_scorer') #Creates or retrieves a logger named ats_resume_scorer
logger.setLevel(logging.INFO) # Sets the minimum logging level to INFO.

#A handler decides where log messages should go.Here, FileHandler sends logs into a file.
file_handler = logging.FileHandler(
    os.path.join(LOG_DIR, "ats_scorer.log")
)
file_handler.setLevel(logging.INFO) #This handler records INFO and higher-severity messages.

file_handler.setFormatter(
    logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )
)
#This decides how the log should look.
# Let's understand the placeholders:
# Placeholder	Meaning
# %(asctime)s	Date and time
# %(levelname)s	Logging level
# %(message)s	Actual message

# This sends logs to the terminal instead of a file.
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.WARNING) #console_handler.setLevel(logging.WARNING)

console_handler.setFormatter(
    logging.Formatter('%(levelname)s: %(message)s')
)

if not logger.handlers:
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)


# =================custom exception handler============


#This means ATSBaseError inherits from Python's built-in Exception class.
class ATSBaseError(Exception):
    """Simple base class for ATS errors."""
    def __init__(self, message: str, user_message: Optional[str] = None, **kwargs):
        super().__init__(message)
        self.message = message
        self.user_message = user_message or 'An error occurred. Please try again.'

class FileUploadError(ATSBaseError):
    pass

class FileParsingError(ATSBaseError):
    pass

class TextExtractionError(ATSBaseError):
    pass


#====Logging Helper Functions============


def log_error(error: Exception, context: Optional[str] = None, **kwargs) -> None:
    """Log an error simply."""
    logger.error(f"Error in {context or 'unknown'}: {error}")

def log_warning(message: str, context: Optional[str] = None, **kwargs) -> None:
    """Log a warning simply."""
    logger.warning(f"{context}: {message}" if context else message)

def log_info(message: str, context: Optional[str] = None, **kwargs) -> None:
    """Log info simply."""
    logger.info(f"{context}: {message}" if context else message)

#Instead of restricting the return type to one specific type, we can use TypeVar.String, Integer, List, Dictionary ,Custom object
T = TypeVar('T')

def with_fallback(
    primary_func: Callable[..., T],
    fallback_func: Callable[..., T],
    *args,
    log_fallback: bool = True,
    **kwargs
) -> Tuple[T, bool]:
    # Remove error_category if passed by accident
    kwargs.pop('error_category', None)
    try:
        return primary_func(*args, **kwargs), False
    except Exception as primary_error:
        if log_fallback:
            log_warning(f"Primary method failed, trying fallback: {primary_error}")
        try:
            return fallback_func(*args, **kwargs), True
        except Exception as fallback_error:
            log_error(fallback_error, context="fallback")
            raise

def get_default_grammar_results() -> Dict:
    return {
        'total_errors':         0,
        'critical_errors':      [],
        'moderate_errors':      [],
        'minor_errors':         [],
        'grammar_score':        None, #100
        'penalty_applied':      0,
        'error_free_percentage': None, #100
        '_component_status':    'unavailable',
        '_note': 'Grammar checking unavailable.'
    }

#This function provides default output when location detection fails.
def get_default_location_results() -> Dict:
    return {
        'location_found':     False,
        'detected_locations': [],
        'privacy_risk':       'unknown',
        'recommendations':    ['Location detection unavailable.'],
        'penalty_applied':    0,
        '_component_status':  'unavailable',
        '_note': 'Location detection unavailable.'
    }

def get_default_skill_validation_results() -> Dict:
    return {
        'validated_skills':     [],
        'unvalidated_skills':   [],
        'validation_percentage': 0.0,
        'skill_project_mapping': {},
        'validation_score':     0.0,
        '_component_status':    'unavailable',
        '_note': 'Skill validation unavailable.'
    }

def get_default_jd_comparison_results() -> Dict:
    return {
        'semantic_similarity': 0.0,
        'matched_keywords':    [],
        'missing_keywords':    [],
        'skills_gap':          [],
        'match_percentage':    0.0,
        '_component_status':   'unavailable',
        '_note': 'JD comparison unavailable.'
    }
