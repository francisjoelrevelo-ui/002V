import cv2
import os
import numpy as np
import threading
from PIL import Image
from modules.utils import DATASET_DIR, MODEL_FILE, TRAINER_DIR

class FaceTrainer:
    def __init__(self):
        self.is_running = False
        self.stop_requested = False
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()

    def train_model(self, callback_progress=None, callback_status=None):
        """Inicia el entrenamiento en un hilo."""
        if self.is_running:
            return
        self.stop_requested = False
        self.is_running = True
        
        thread = threading.Thread(target=self._train_loop, args=(callback_progress, callback_status))
        thread.daemon = True
        thread.start()

    def stop(self):
        """Solicita detener el entrenamiento."""
        self.stop_requested = True

    def delete_model(self):
        """Elimina el modelo existente."""
        if os.path.exists(MODEL_FILE):
            os.remove(MODEL_FILE)
            return True
        return False

    def _train_loop(self, callback_progress, callback_status):
        try:
            if callback_status: callback_status("Preparando datos...")
            
            image_paths = []
            # Recorrer todos los directorios (IDs)
            user_dirs = [d for d in os.listdir(DATASET_DIR) if os.path.isdir(os.path.join(DATASET_DIR, d))]
            
            for user_id in user_dirs:
                user_path = os.path.join(DATASET_DIR, user_id)
                for file_name in os.listdir(user_path):
                    if file_name.endswith(".jpg"):
                        image_paths.append(os.path.join(user_path, file_name))

            if not image_paths:
                if callback_status: callback_status("No hay datos para entrenar.")
                self.is_running = False
                return

            faces = []
            ids = []
            total_images = len(image_paths)
            
            if callback_status: callback_status(f"Procesando {total_images} imágenes...")

            for i, path in enumerate(image_paths):
                if self.stop_requested:
                    if callback_status: callback_status("Entrenamiento detenido por el usuario.")
                    self.is_running = False
                    return

                # Cargar imagen y convertir a escala de grises
                pil_image = Image.open(path).convert('L')
                img_numpy = np.array(pil_image, 'uint8')
                
                # Obtener ID del usuario desde el nombre del archivo o carpeta
                # Formato esperado: User.ID.Count.jpg dentro de carpeta ID
                try:
                    user_id = int(os.path.split(path)[-1].split(".")[1])
                    faces.append(img_numpy)
                    ids.append(user_id)
                except Exception as e:
                    print(f"Error procesando {path}: {e}")

                if callback_progress:
                    callback_progress(i + 1, total_images)

            if self.stop_requested:
                if callback_status: callback_status("Cancelado antes de guardar.")
                self.is_running = False
                return

            if callback_status: callback_status("Entrenando modelo LBPH (esto puede tardar)...")
            
            # Entrenamiento
            # Nota: LBPH de OpenCV entrena "desde cero" con el conjunto de datos proporcionado.
            # Para "incremental" real sin re-leer todo, necesitaríamos usar .update() 
            # pero eso requiere gestionar qué datos son nuevos. 
            # Dado que LBPH es rápido, re-entrenar completo es más seguro y sencillo para consistencia
            # a menos que sean millones de imágenes.
            # Sin embargo, el usuario pidió "seguir entrenando". 
            # Si existe un modelo previo, podríamos intentar cargarlo y usar update,
            # pero update() requiere que el modelo esté cargado.
            
            if os.path.exists(MODEL_FILE):
                try:
                    self.recognizer.read(MODEL_FILE)
                    # Si leemos, usamos update
                    self.recognizer.update(faces, np.array(ids))
                    if callback_status: callback_status("Modelo actualizado correctamente.")
                except:
                    # Si falla, entrenamos de cero
                    self.recognizer.train(faces, np.array(ids))
                    if callback_status: callback_status("Modelo creado correctamente.")
            else:
                self.recognizer.train(faces, np.array(ids))
                if callback_status: callback_status("Modelo creado correctamente.")

            # Guardar
            if not os.path.exists(TRAINER_DIR):
                os.makedirs(TRAINER_DIR)
            self.recognizer.write(MODEL_FILE)
            
            if callback_status: callback_status("Entrenamiento finalizado y guardado.")

        except Exception as e:
            if callback_status: callback_status(f"Error: {e}")
        finally:
            self.is_running = False
