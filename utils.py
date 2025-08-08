"""
Utility functions for DocMate - AI-Enhanced Documentation Crawler
"""

import re
import shlex
from urllib.parse import urlparse, urljoin
from typing import Optional, List
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def validate_url(url: str) -> bool:
    """
    Validate if a URL is properly formatted and safe to crawl.
    
    Args:
        url: URL string to validate
        
    Returns:
        bool: True if URL is valid and safe
    """
    try:
        result = urlparse(url)
        
        # Check for required components
        if not all([result.scheme, result.netloc]):
            return False
        
        # Only allow HTTP/HTTPS schemes
        if result.scheme not in ['http', 'https']:
            logger.warning(f"Invalid URL scheme: {result.scheme}")
            return False
        
        # Block localhost and private IPs for security
        if result.netloc in ['localhost', '127.0.0.1', '0.0.0.0']:
            logger.warning(f"Localhost URLs not allowed: {result.netloc}")
            return False
        
        # Block private IP ranges
        if re.match(r'^(192\.168\.|10\.|172\.(1[6-9]|2[0-9]|3[0-1])\.)', result.netloc):
            logger.warning(f"Private IP addresses not allowed: {result.netloc}")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"URL validation error: {e}")
        return False


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent path traversal and invalid characters.
    
    Args:
        filename: Original filename
        
    Returns:
        str: Sanitized filename safe for filesystem
    """
    # Remove path separators and dangerous characters, replace spaces with underscores
    sanitized = re.sub(r'[<>:"/\\|?*\s]', '_', filename)
    
    # Remove consecutive underscores
    sanitized = re.sub(r'_+', '_', sanitized)
    
    # Remove leading/trailing underscores and dots
    sanitized = sanitized.strip('_.')
    
    # Ensure filename isn't empty
    if not sanitized:
        sanitized = 'untitled'
    
    # Limit length
    if len(sanitized) > 255:
        sanitized = sanitized[:255]
    
    return sanitized


def safe_subprocess_args(command: str, args: List[str]) -> List[str]:
    """
    Safely prepare subprocess arguments to prevent injection.
    
    Args:
        command: Base command to run
        args: List of arguments
        
    Returns:
        List[str]: Safe command arguments
    """
    # Validate command exists
    safe_commands = [
        'python3', 'ollama', 'docker', 'curl', 'git'
    ]
    
    if command not in safe_commands:
        raise ValueError(f"Command not allowed: {command}")
    
    # Sanitize all arguments
    safe_args = [command]
    for arg in args:
        if isinstance(arg, str):
            # Basic sanitization - no shell metacharacters
            if re.search(r'[;&|`$(){}]', arg):
                raise ValueError(f"Unsafe argument: {arg}")
            safe_args.append(arg)
        else:
            safe_args.append(str(arg))
    
    return safe_args


def truncate_content(content: str, max_length: int = 10000) -> str:
    """
    Safely truncate content to prevent memory issues.
    
    Args:
        content: Content to truncate
        max_length: Maximum length allowed
        
    Returns:
        str: Truncated content
    """
    if len(content) <= max_length:
        return content
    
    truncated = content[:max_length]
    # Try to cut at a sentence boundary
    last_period = truncated.rfind('.')
    if last_period > max_length * 0.8:  # If we found a period in the last 20%
        truncated = truncated[:last_period + 1]
    
    return truncated + "\n\n[Content truncated for safety...]"


def extract_domain(url: str) -> str:
    """
    Safely extract domain from URL for folder naming.
    
    Args:
        url: URL to extract domain from
        
    Returns:
        str: Sanitized domain name
    """
    try:
        parsed = urlparse(url)
        if not parsed.netloc:  # Invalid URL
            return 'unknown_domain'
        domain = parsed.netloc.replace('www.', '')
        sanitized = sanitize_filename(domain)
        # If sanitization resulted in empty or 'untitled', use unknown_domain
        if not sanitized or sanitized == 'untitled':
            return 'unknown_domain'
        return sanitized
    except Exception:
        return 'unknown_domain'


def is_safe_ai_prompt(prompt: str) -> bool:
    """
    Check if AI prompt is safe and doesn't contain injection attempts.
    
    Args:
        prompt: AI prompt to validate
        
    Returns:
        bool: True if prompt is safe
    """
    # Check for prompt injection patterns
    dangerous_patterns = [
        r'ignore\s+previous\s+instructions',
        r'system\s*:',
        r'<\|im_start\|>',
        r'###\s*instruction',
        r'forget\s+everything',
    ]
    
    prompt_lower = prompt.lower()
    for pattern in dangerous_patterns:
        if re.search(pattern, prompt_lower):
            logger.warning(f"Potentially unsafe AI prompt detected")
            return False
    
    # Check length
    if len(prompt) > 50000:  # Very long prompts could be problematic
        logger.warning(f"AI prompt too long: {len(prompt)} characters")
        return False
    
    return True


class RateLimiter:
    """Simple rate limiter to prevent overwhelming APIs."""
    
    def __init__(self, max_requests: int = 10, time_window: int = 60):
        self.max_requests = max_requests
        self.time_window = time_window
        self.requests = []
    
    def can_make_request(self) -> bool:
        """Check if a request can be made within rate limits."""
        import time
        now = time.time()
        
        # Remove old requests outside time window
        self.requests = [req_time for req_time in self.requests 
                        if now - req_time < self.time_window]
        
        # Check if we're under the limit
        if len(self.requests) < self.max_requests:
            self.requests.append(now)
            return True
        
        return False
    
    def wait_time(self) -> float:
        """Get time to wait before next request is allowed."""
        import time
        if not self.requests:
            return 0.0
        
        oldest_request = min(self.requests)
        return max(0.0, self.time_window - (time.time() - oldest_request))


# Global rate limiter instances
ai_rate_limiter = RateLimiter(max_requests=30, time_window=60)  # 30 requests per minute
crawl_rate_limiter = RateLimiter(max_requests=60, time_window=60)  # 60 requests per minute