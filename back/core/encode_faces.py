import pandas as pd
from deepface import DeepFace
import os
#  Este modelo ya está preentrenado y disponible en DeepFace
#  y es para reconocimiento facial


class FacialRecognitionSystem:
    #  le pondemos de esra forma a la clase
    def __init__(self, dataset_path="data/profiles.csv"):
        # Este es el constructor de la clase
        self.dataset_path = dataset_path
        self.known_faces = self.load_dataset()
        #  self es un atributo de la clase es como poner this. en otros
        # lenguajes

    def load_dataset(self):
     
        try:
            df = pd.read_csv(self.dataset_path)
            known_faces = {}
            
            for index, row in df.iterrows():
                # VERIFICAR SI HAY MULTIPLES FOTOS
                if ';' in str(row['photo_path']):
                    # Separar por ; y limpiar espacios
                    photo_paths = [p.strip() for p in row['photo_path'].
                                   split(';')]
                    print(f"   {row['name']} tiene {len(photo_paths)} fotos: "
                          f"{photo_paths}")
                else:
                    # Una sola foto
                    photo_paths = [row['photo_path']]
                
                # Filtrar fotos que existen
                existing_photos = []
                for photo_path in photo_paths:
                    full_path = photo_path
                    if not full_path.startswith('data/'):
                        full_path = f"data/{full_path}"
                    
                    if os.path.exists(full_path):
                        existing_photos.append(full_path)
                    else:
                        print(f"      Foto no encontrada: {full_path}")
                
                if existing_photos:
                    known_faces[row['name']] = {
                        'photo_paths': existing_photos,
                        'age': row['age'],
                        'personality': row['personality'],
                        'antecedents': row['antecedents'],
                        'risk_label': row['risk_label']
                    }
                    print(f"   {row['name']} - {len(existing_photos)} "
                          f"fotos cargadas")
                else:
                    print(f"   {row['name']} - No hay fotos validas")
            
            print(f"Base de datos cargada: {len(known_faces)} personas")
            return known_faces
            
        except Exception as e:
            print(f"Error cargando CSV: {e}")
            return {}
    
    def recognize_face(self, image_path):
        print(f"Analizando imagen: {image_path}")
        
        if not os.path.exists(image_path):
            return {'name': 'Error', 'risk': 'Imagen no encontrada', 
                    'confidence': 0}
        
        try:
            best_match = None
            best_confidence = 0
            all_results = {}
            
            print(f"Comparando con {len(self.known_faces)} personas: "
                  f"{list(self.known_faces.keys())}")
            
            # ITERAR SOBRE TODAS LAS PERSONAS
            for name, info in self.known_faces.items():
                person_confidences = []
                print(f"\n   COMPARANDO CON: {name}")
                print(f"      Tiene {len(info['photo_paths'])} fotos "
                      f"para comparar")
                
                # Comparar con CADA foto de esta persona
                for i, ref_photo in enumerate(info['photo_paths']):
                    try:
                        result = DeepFace.verify(
                            img1_path=image_path,
                            img2_path=ref_photo,
                            model_name='VGG-Face',
                            enforce_detection=False,
                            distance_metric='cosine'
                        )
                        
                        confidence = 1 - result['distance']
                        person_confidences.append(confidence)
                        print(f"      Foto {i+1}: {confidence:.3f}")
                        
                    except Exception as e:
                        print(f"      Error con foto {i+1}: {e}")
                        continue
                
                # Calcular confianza promedio/maxima
                if person_confidences:
                    avg_confidence = (sum(person_confidences) /
                                      len(person_confidences))
                    max_confidence = max(person_confidences)
                    final_confidence = max(avg_confidence, max_confidence)
                    
                    all_results[name] = final_confidence
                    
                    print(f"   {name}: Avg={avg_confidence:.3f}, "
                          f"Max={max_confidence:.3f}, "
                          f"Final={final_confidence:.3f}")
                    
                    # Actualizar mejor coincidencia
                    if final_confidence > best_confidence:
                        best_confidence = final_confidence
                        best_match = {
                            'name': name,
                            'risk': info['risk_label'],
                            'confidence': round(final_confidence, 3),
                            'details': info
                        }
                        print(f"   NUEVA MEJOR COINCIDENCIA: {name}")
                else:
                    print(f"   {name}: No se pudo comparar con ninguna foto")
                    all_results[name] = 0
            
            # MOSTRAR RANKING COMPLETO
            print("RANKING FINAL DE CONFIANZAS:")
            for name, conf in sorted(all_results.items(),
                                     key=lambda x: x[1], reverse=True):
                print(f"   {name}: {conf:.3f}")
            
            if best_match and best_confidence > 0.31:
                print(f"PERSONA IDENTIFICADA: {best_match['name']}")
                return best_match
            else:
                print(f"No se identifico a nadie (mejor:"
                      f" {best_confidence:.3f})")
                return {'name': 'Desconocido', 'risk': 'No evaluado', 
                        'confidence': best_confidence}
                
        except Exception as e:
            print(f"Error: {e}")
            return {'name': 'Error', 'risk': 'Error procesamiento', 
                    'confidence': 0}