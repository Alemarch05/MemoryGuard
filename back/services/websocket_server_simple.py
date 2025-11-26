# services/websocket_server_simple.py - VERSIÓN SIMPLE Y CONFIABLE
import json
import logging
from datetime import datetime
from websocket_server import WebsocketServer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("WebSocketServer")


class SimpleWebSocketServer:
    def __init__(self, host='localhost', port=8765):
        self.host = host
        self.port = port
        self.connected_clients = []
        self.server = None
        logger.info(f"WebSocket Server configurado en {host}:{port}")
    
    def new_client(self, client, server):
        self.connected_clients.append(client)
        client_info = f"{client['address'][0]}:{client['address'][1]}"
        logger.info(f"Cliente conectado: {client_info}")
        logger.info(f"Clientes conectados: {len(self.connected_clients)}")
        
        # Enviar mensaje de bienvenida
        welcome_msg = {
            "type": "connection_established",
            "message": "Conectado al sistema de reconocimiento facial",
            "timestamp": datetime.now().isoformat(),
            "connected_clients": len(self.connected_clients)
        }
        self.server.send_message(client, json.dumps(welcome_msg))
        logger.info(f"📤 Mensaje de bienvenida enviado a {client_info}")
    
    def client_left(self, client, server):
        """Se llama cuando un cliente se desconecta"""
        if client in self.connected_clients:
            self.connected_clients.remove(client)
            client_info = f"{client['address'][0]}:{client['address'][1]}"
            logger.info(f"❌ Cliente desconectado: {client_info}")
            logger.info(f"📊  conectados: {len(self.connected_clients)}")
    
    def message_received(self, client, server, message):
        """Se llama cuando se recibe un mensaje del cliente"""
        client_info = f"{client['address'][0]}:{client['address'][1]}"
        try:
            data = json.loads(message)
            logger.info(f"📨 Mensaje recibido de {client_info}: {data}")
        except json.JSONDecodeError:
            logger.warning(f"⚠️ Mensaje no JSON de {client_info}: {message}")
    
    def broadcast_detection(self, detection_data):
        if not self.connected_clients:
            logger.info("No hay clientes conectados")
            return 0
        
        message = {
            "type": "face_detected",
            "data": detection_data,
            "timestamp": datetime.now().isoformat(),
            "server_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        message_json = json.dumps(message, ensure_ascii=False)
        
        try:
            self.server.send_message_to_all(message_json)
            logger.info(f"Detección {len(self.connected_clients)} clientes")
            return len(self.connected_clients)
        except Exception as e:
            logger.error(f"❌ Error enviando detección: {e}")
            return 0
    
    def start_server(self):
        logger.info(f"WebSocket Server en ws://{self.host}:{self.port}")
        try:
            self.server = WebsocketServer(
                host=self.host,
                port=self.port
            )
            self.server.set_fn_new_client(self.new_client)
            self.server.set_fn_client_left(self.client_left)
            self.server.set_fn_message_received(self.message_received)
            
            logger.info("WebSocket Server iniciado correctamente")
            return self.server
        except Exception as e:
            logger.error(f"Error iniciando WebSocket Server: {e}")
            raise
    
    def run_forever(self):
        """Ejecuta el servidor indefinidamente"""
        if self.server:
            self.server.run_forever()

# Instancia global


websocket_server = SimpleWebSocketServer()


def start_websocket_server():
    """Función para iniciar el servidor"""
    return websocket_server.start_server()


def send_detection_sync(detection_data):
    return websocket_server.broadcast_detection(detection_data)


if __name__ == "__main__":
    print("INICIANDO WEBSOCKET SERVER SIMPLIFICADO")
    server = start_websocket_server()
    print("Servidor iniciado. Presiona Ctrl+C para detener.")
    try:
        server.run_forever()
    except KeyboardInterrupt:
        print("\WebSocket Server detenido")