"""
User routes package
"""

from flask import Blueprint

user_bp = Blueprint('user', __name__)

# Import user route modules  
from . import dashboard
from . import browse
from . import booking
from . import profile