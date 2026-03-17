from .main import app
from .database import Base, engine, SessionLocal, Item

__all__ = ['app', 'Base', 'engine', 'SessionLocal', 'Item']

__version__ = '1.0.0'

print(f"Loading app module version {__version__}")