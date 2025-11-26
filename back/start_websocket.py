# start_simple.py - TODO EN UNO
import threading
import time
from services.websocket_server_simple import start_websocket_server
from main import main_auto


def run_websocket():
    print("INICIANDO WEBSOCKET SERVER")
    server = start_websocket_server()
    print("WebSocket Server listo en ws://localhost:8765")
    server.run_forever()


def run_main():
    time.sleep(2) 
    print("INICIANDO SISTEMA DE RECONOCIMIENTO...")
    
    try:
        while True:
            main_auto()
            print("\n" + "="*60)
            print("SISTEMA LISTO PARA NUEVA DETECCIÓN")
            print("Presiona Ctrl+C para salir")
            print("="*60 + "\n")
            time.sleep(5)
    except KeyboardInterrupt:
        print("Sistema detenido")


if __name__ == "__main__":
    print("SISTEMA COMPLETO - WEBSOCKET + RECONOCIMIENTO")
    print("=" * 50)
    
    ws_thread = threading.Thread(target=run_websocket, daemon=True)
    ws_thread.start()
    
    time.sleep(3)
    run_main()