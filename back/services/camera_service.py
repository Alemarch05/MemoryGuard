# services/camera_detector_auto.py
# pylint: disable=no-member
import cv2
import os
import time


class CameraDetectorAuto:
    def __init__(self, camera_index=0):
        self.camera_index = camera_index
        self.cap = None
        # Cargar clasificador de rostros
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
    
    def start_camera(self):
        try:
            self.cap = cv2.VideoCapture(self.camera_index)
            if not self.cap.isOpened():
                self.cap = cv2.VideoCapture(1)
            
            if not self.cap.isOpened():
                print("No se puede acceder a ninguna camara")
                return False
            
            print("Camara iniciada - Buscando rostros automaticamente")
            return True
            
        except Exception as e:
            print(f"Error iniciando camara: {e}")
            return False
    
    def detect_and_capture(self, filename="temp/test_face.jpg", 
                           min_face_size=100, max_wait_time=30):
       
        if not self.start_camera():
            return False, None
        
        try:
            os.makedirs("temp", exist_ok=True)
            start_time = time.time()
            face_detected = False
            
            print("Buscando rostros... Presiona 'q' para cancelar")
            
            while True:
                # Verificar tiempo maximo
                if time.time() - start_time > max_wait_time:
                    print("Tiempo maximo agotado")
                    break
                
                ret, frame = self.cap.read()
                if not ret:
                    print("Error leyendo camara")
                    break
                
                # Convertir a escala de grises para deteccion
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                faces = self.face_cascade.detectMultiScale(
                    gray,
                    scaleFactor=1.1,
                    minNeighbors=5,
                    minSize=(min_face_size, min_face_size)
                )
                
                frame_with_faces = frame.copy()
                for (x, y, w, h) in faces:
                    cv2.rectangle(frame_with_faces, (x, y), 
                                  (x + w, y + h), (0, 255, 0), 2)
                    cv2.putText(frame_with_faces, "ROSTRO DETECTADO", 
                                (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 
                                0.5, (0, 255, 0), 2)
                
                # Mostrar informacion
                cv2.putText(frame_with_faces, 
                            "Buscando rostros automaticamente", 
                            (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, 
                            (0, 255, 0), 2)
                cv2.putText(frame_with_faces, 
                            f"Rostros detectados: {len(faces)}", 
                            (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, 
                            (255, 255, 255), 2)
                cv2.putText(frame_with_faces, 
                            "Presiona 'q' para cancelar", 
                            (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, 
                            (0, 0, 255), 2)
                
                cv2.imshow('Deteccion Automatica de Rostros', 
                           frame_with_faces)
                
                # Si se detecta al menos un rostro, capturar
                if len(faces) > 0 and not face_detected:
                    print("Rostro detectado! Capturando en 2 segundos...")
                    face_detected = True
                    
                    # Esperar 2 segundos para estabilizar
                    cv2.waitKey(2000)
                    
                    # Capturar frame final
                    ret, final_frame = self.cap.read()
                    if ret:
                        cv2.imwrite(filename, final_frame)
                        print(f"Foto guardada: {filename}")
                        
                        # Mostrar confirmacion
                        cv2.putText(final_frame, "CAPTURADO", 
                                    (50, 120), cv2.FONT_HERSHEY_SIMPLEX, 
                                    1, (0, 255, 0), 3)
                        cv2.imshow('Deteccion Automatica de Rostros', 
                                   final_frame)
                        cv2.waitKey(1000)
                        
                        self._cleanup()
                        return True, filename
                
                # Salir con tecla 'q'
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    print("Busqueda cancelada por el usuario")
                    break
            
            self._cleanup()
            return False, None
            
        except Exception as e:
            print(f"Error en deteccion: {e}")
            self._cleanup()
            return False, None
    
    def _cleanup(self):
        """Limpia recursos"""
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()