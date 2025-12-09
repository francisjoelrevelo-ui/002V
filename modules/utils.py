import os
import cv2

# Rutas Base
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
TRAINER_DIR = os.path.join(BASE_DIR, "trainer")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
MODEL_FILE = os.path.join(TRAINER_DIR, "model.yml")

def check_dirs():
    """Crea las carpetas necesarias si no existen."""
    for path in [DATASET_DIR, TRAINER_DIR, REPORTS_DIR]:
        if not os.path.exists(path):
            os.makedirs(path)

def get_user_dataset_path(user_id):
    """Devuelve la ruta de la carpeta de imágenes de un usuario específico."""
    user_path = os.path.join(DATASET_DIR, str(user_id))
    if not os.path.exists(user_path):
        os.makedirs(user_path)
    return user_path

def count_user_images(user_id):
    """Cuenta cuántas imágenes tiene un usuario en su dataset."""
    path = os.path.join(DATASET_DIR, str(user_id))
    if not os.path.exists(path):
        return 0
    return len([name for name in os.listdir(path) if os.path.isfile(os.path.join(path, name))])
