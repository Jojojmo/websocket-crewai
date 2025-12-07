import json
from asgiref.sync import async_to_sync
from app.api.websocket import manager

def send_log_to_clients(data: dict):
    """
    Função utilitária para enviar logs ao WebSocket
    a partir de contextos síncronos (CrewAI).
    """
    message = json.dumps(data, default=str)
    # async_to_sync cria a ponte para o loop de eventos
    async_to_sync(manager.broadcast)(message)