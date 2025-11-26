# main_auto.py
import os
import time
import traceback
from services.camera_service import CameraDetectorAuto
from core.encode_faces import FacialRecognitionSystem
from services.database_service import DatabaseService
from services.websocket_server_simple import send_detection_sync  # Nueva


def main_auto():
    print("SISTEMA AUTOMATICO - DETECCION AUTOMATICA DE ROSTROS")
    print("=" * 60)
    
    # Inicializar sistemas
    detector = CameraDetectorAuto()
    fr_system = FacialRecognitionSystem()
    db_service = DatabaseService()
    
    try:
        print("\n1. BUSCANDO ROSTROS AUTOMATICAMENTE")
        print("   - Colocate frente a la camara")
        print("   - El sistema detectara automaticamente tu rostro")
        print("   - Presiona 'q' para cancelar la busqueda")
        
        success, photo_path = detector.detect_and_capture(
            "temp/test_face.jpg",
            min_face_size=100,
            max_wait_time=30
        )
        
        if not success:
            print("No se detecto ningun rostro")
            return
        
        print("\n2. PROCESANDO RECONOCIMIENTO...")
        time.sleep(1)
        
        resultado = fr_system.recognize_face(photo_path)
        
        print("\n3. RESULTADO FINAL:")
        print("=" * 50)
        print(f"Persona: {resultado['name']}")
        print(f"Riesgo: {resultado['risk']}")
        print(f"Confianza: {resultado['confidence'] * 100:.1f}%")
        
        if resultado['name'] not in ['Desconocido', 'Error']:
            # Mostrar detalles de manera segura
            detalles = resultado.get('details', {})
            print(f"Edad: {detalles.get('age', 'No disponible')}")
            print(f"Personalidad: {detalles.get(
                'personality', 'No disponible')}")
            print(f"Antecedentes: {detalles.get(
                'antecedents', 'No disponible')}")
        
        print("=" * 50)
        
        # REGISTRAR EN BITÁCORA
        print("\n4. REGISTRANDO EN BITÁCORA...")
        if db_service.registrar_deteccion(resultado):
            print("Registro completado exitosamente!")
        else:
            print("Error al guardar en bitácora")
        
        # NUEVO: ENVIAR VIA WEBSOCKET
        print("\n5. ENVIANDO NOTIFICACIÓN AL FRONTEND...")
        detection_data = {
            "name": resultado['name'],
            "risk": resultado['risk'],
            "confidence": resultado['confidence'],
            "age": resultado.get('details', {}).get('age', ''),
            "personality": resultado.get('details', {}).get('personality', ''),
            "antecedents": resultado.get('details', {}).get('antecedents', '')
        }
        
        send_detection_sync(detection_data)
        print("Notificación enviada via WebSocket")
        
    except Exception as e:
        print(f"Error en el sistema: {e}")
        print("Detalles del error:")
        traceback.print_exc()
    finally:
        # Limpiar archivo temporal
        if os.path.exists("temp/test_face.jpg"):
            try:
                os.remove("temp/test_face.jpg")
                print("Archivo temporal eliminado")
            except Exception as e:
                print(f"Error al eliminar archivo temporal: {e}")
                pass


if __name__ == "__main__":
    main_auto()