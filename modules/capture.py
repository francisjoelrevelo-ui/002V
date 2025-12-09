import cv2
import os
import threading
from modules.utils import get_user_dataset_path
from modules.database import insert_user, update_image_count

class FaceCapture:
    def __init__(self):
        self.is_running = False
        self.cap = None

    def start_capture(self, user_id, user_name, limit=100, callback_progress=None, callback_finish=None, display_callback=None):
        """Inicia el proceso de captura en un hilo separado."""
        if self.is_running:
            return
            
        self.is_running = True
        thread = threading.Thread(target=self._capture_loop, args=(user_id, user_name, limit, callback_progress, callback_finish, display_callback))
        thread.daemon = True
        thread.start()

    def stop(self):
        self.is_running = False

    def _capture_loop(self, user_id, user_name, limit, callback_progress, callback_finish, display_callback):
        # Registrar usuario en DB
        insert_user(user_id, user_name)
        
        # Preparar directorios
        user_path = get_user_dataset_path(user_id)
        
        # Iniciar cámara
        self.cap = cv2.VideoCapture(0)
        face_detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        
        count = 0
        existing_images = len([f for f in os.listdir(user_path) if f.endswith('.jpg')])
        start_index = existing_images + 1
        
        while self.is_running and count < limit:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_detector.detectMultiScale(gray, 1.3, 5)
            
            for (x, y, w, h) in faces:
                if not self.is_running: break
                
                # Guardar imagen (solo region facial en gris)
                img_name = f"User.{user_id}.{start_index + count}.jpg"
                cv2.imwrite(os.path.join(user_path, img_name), gray[y:y+h, x:x+w])
                count += 1
                
                # Dibujar rectangulo visual en el frame original
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            
            if callback_progress:
                callback_progress(count, limit)

            if display_callback:
                # Convertir a RGB para mostrar en GUI
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                display_callback(rgb_frame)

            # Pequeña pausa
            cv2.waitKey(30)

        # Finalizar
        self.cap.release()
        update_image_count(user_id, start_index + count - 1)
        self.is_running = False
        
        if callback_finish:
            callback_finish(count)
