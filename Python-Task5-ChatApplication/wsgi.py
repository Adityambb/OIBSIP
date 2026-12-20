"""Production WSGI entrypoint (single worker; WebSocket threading)."""
from app import create_app
app,socketio=create_app()
