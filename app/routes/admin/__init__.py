"""
Admin routes package
"""

from flask import Blueprint

admin_bp = Blueprint('admin', __name__)

# Import admin route modules
from . import dashboard
from . import users
# TODO: Add more admin modules as needed
# from . import vendors
# from . import categories
# from . import reports