"""PythonAnywhere WSGI entry point (also usable locally: `flask --app wsgi run`)."""
import os, sys
path = os.path.dirname(os.path.abspath(__file__))
if path not in sys.path:
    sys.path.insert(0, path)
from app import create_app
application = create_app()
app = application
