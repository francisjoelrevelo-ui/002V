import cv2
import os
import threading
import time
from modules.utils import MODEL_FILE
from modules.database import get_user_name, log_attendance

class FaceRecognizer:
    def __init__(self):
        self.is_running = False
        self.cap = None
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.min_confidence = 40  # Umbral
        
    def start_recognition(self, display_callback=None):
        if not os.path.exists(MODEL_FILE):
            return "Error: Modelo no encontrado. Entrena primero."
        
        self.recognizer.read(MODEL_FILE)
        self.is_running = True
        
        thread = threading.Thread(target=self._recognition_loop, args=(display_callback,))
        thread.daemon = True
        thread.start()
        return "Iniciando reconocimiento..."

    def stop(self):
        self.is_running = False
        if self.cap:
            self.cap.release()

    def _recognition_loop(self, display_callback):
        self.cap = cv2.VideoCapture(0)
        face_detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        
        font = cv2.FONT_HERSHEY_SIMPLEX
        
        while self.is_running:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_detector.detectMultiScale(
                gray,
                scaleFactor=1.2,
                minNeighbors=5,
                minSize=(int(0.1*frame.shape[1]), int(0.1*frame.shape[0])),
            )
            
            for (x, y, w, h) in faces:
                # Ensure ints
                x, y, w, h = int(x), int(y), int(w), int(h)
                
                # Bounds check (optional but safe)
                h_img, w_img = frame.shape[:2]
                if x < 0 or y < 0 or x+w > w_img or y+h > h_img:
                    continue

                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                
                try:
                    # ROI validation
                    roi = gray[y:y+h, x:x+w]
                    if roi.size == 0: continue

                    id, confidence = self.recognizer.predict(roi)
                    
                    # LBPH: 0 es match perfecto. < 100 es bueno. (Depende implementacion, a veces 0 es perfecto)
                    # Convertimos a porcentaje de confianza "humano"
                    if confidence < 100:
                        name = get_user_name(id)
                        confidence_val = round(100 - confidence)
                        if confidence_val < 0: confidence_val = 0
                        confidence_text = f"{confidence_val}%"
                        
                        # Logear asistencia solo si alta confianza
                        if confidence_val > self.min_confidence:
                            log_attendance(id, name, f"{confidence_val}%")
                            
                    else:
                        name = "Desconocido"
                        confidence_text = f"{0}%"
                    
                    # Draw Text
                    cv2.putText(frame, str(name), (x, y-10), font, 0.8, (255, 255, 255), 2)
                    cv2.putText(frame, str(confidence_text), (x, y+h+20), font, 0.8, (255, 255, 0), 1)
                    
                except Exception as e:
                    print(f"Recog error: {e}")
            
            # Enviar frame a GUI
            if display_callback:
                # Convertir color para Tkinter/Pillow (BGR a RGB)
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                display_callback(rgb_frame)
            
            # Pequeña pausa para rendimiento
            time.sleep(0.03)
            
        self.cap.release()
