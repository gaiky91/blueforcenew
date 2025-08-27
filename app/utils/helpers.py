"""
Helper utility functions for common operations
"""

from datetime import datetime, timedelta
import re

def format_currency(amount, currency_symbol='$'):
    """Format amount as currency."""
    if amount is None:
        return f"{currency_symbol}0.00"
    return f"{currency_symbol}{amount:,.2f}"

def format_datetime(dt, format_str='%Y-%m-%d %H:%M'):
    """Format datetime object to string."""
    if dt is None:
        return "N/A"
    return dt.strftime(format_str)

def format_date(date_obj, format_str='%Y-%m-%d'):
    """Format date object to string."""
    if date_obj is None:
        return "N/A"
    return date_obj.strftime(format_str)

def format_time(time_obj, format_str='%H:%M'):
    """Format time object to string."""
    if time_obj is None:
        return "N/A"
    return time_obj.strftime(format_str)

def calculate_rating(current_rating, current_count, new_rating):
    """Calculate new average rating."""
    if current_count == 0:
        return new_rating
    
    total_rating = (current_rating * current_count) + new_rating
    return total_rating / (current_count + 1)

def time_ago(dt):
    """Get human-readable time difference."""
    if dt is None:
        return "Unknown"
    
    now = datetime.utcnow()
    diff = now - dt
    
    if diff.days > 365:
        years = diff.days // 365
        return f"{years} year{'s' if years > 1 else ''} ago"
    elif diff.days > 30:
        months = diff.days // 30
        return f"{months} month{'s' if months > 1 else ''} ago"
    elif diff.days > 0:
        return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours} hour{'s' if hours > 1 else ''} ago"
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
    else:
        return "Just now"

def truncate_text(text, max_length=100, suffix='...'):
    """Truncate text to specified length."""
    if not text or len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix

def clean_phone_number(phone):
    """Clean and format phone number."""
    if not phone:
        return ""
    
    # Remove all non-digit characters
    cleaned = re.sub(r'\D', '', phone)
    
    # Format as (XXX) XXX-XXXX for US numbers
    if len(cleaned) == 10:
        return f"({cleaned[:3]}) {cleaned[3:6]}-{cleaned[6:]}"
    elif len(cleaned) == 11 and cleaned[0] == '1':
        return f"+1 ({cleaned[1:4]}) {cleaned[4:7]}-{cleaned[7:]}"
    else:
        return phone  # Return original if can't format

def generate_slug(text):
    """Generate URL-friendly slug from text."""
    if not text:
        return ""
    
    # Convert to lowercase and replace spaces with hyphens
    slug = re.sub(r'[^\w\s-]', '', text.lower())
    slug = re.sub(r'[-\s]+', '-', slug)
    return slug.strip('-')

def get_file_extension(filename):
    """Get file extension from filename."""
    if not filename or '.' not in filename:
        return ""
    return filename.rsplit('.', 1)[1].lower()

def is_allowed_file(filename, allowed_extensions):
    """Check if file extension is allowed."""
    return ('.' in filename and 
            get_file_extension(filename) in allowed_extensions)

def paginate_query(query, page=1, per_page=20):
    """Paginate a SQLAlchemy query."""
    return query.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

def get_status_badge_class(status):
    """Get CSS class for status badges."""
    status_classes = {
        'initiated': 'badge-warning',
        'accepted': 'badge-info', 
        'in_progress': 'badge-primary',
        'completed': 'badge-success',
        'cancelled': 'badge-danger',
        'active': 'badge-success',
        'inactive': 'badge-secondary'
    }
    return status_classes.get(status.lower(), 'badge-secondary')

def get_rating_stars(rating, max_rating=5):
    """Generate star rating HTML."""
    if rating is None:
        rating = 0
    
    full_stars = int(rating)
    half_star = 1 if (rating - full_stars) >= 0.5 else 0
    empty_stars = max_rating - full_stars - half_star
    
    stars = '★' * full_stars
    if half_star:
        stars += '☆'
    stars += '☆' * empty_stars
    
    return stars

def validate_and_format_email(email):
    """Validate and format email address."""
    if not email:
        return None
    
    email = email.strip().lower()
    
    # Basic email validation
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if re.match(email_pattern, email):
        return email
    return None

def generate_search_tokens(text):
    """Generate search tokens from text for better search functionality."""
    if not text:
        return []
    
    # Convert to lowercase and split into words
    words = re.findall(r'\b\w+\b', text.lower())
    
    # Remove common stop words
    stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
    tokens = [word for word in words if word not in stop_words and len(word) > 2]
    
    return list(set(tokens))  # Remove duplicates