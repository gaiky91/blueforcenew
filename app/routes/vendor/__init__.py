"""
Vendor routes package
"""

from flask import Blueprint

vendor_bp = Blueprint('vendor', __name__)

# Import vendor route modules
from . import dashboard
from . import employees
from . import categories
from . import requests
from . import profile