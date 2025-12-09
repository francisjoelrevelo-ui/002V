# Sistema Profesional de Reconocimiento Facial

Este es un sistema completo y modular de reconocimiento facial desarrollado en Python. Permite la gestión de usuarios, entrenamiento de modelos con algoritmos LBPH, reconocimiento en tiempo real y generación de reportes de asistencia.

## 📋 Características Principales

*   **Gestión de Usuarios**: Captura de rostros mediante webcam, creación automática de datasets y registro en base de datos SQLite.
*   **Entrenamiento Controlado**:
    *   Entrenamiento incremental (permite añadir imágenes a usuarios existentes).
    *   Posibilidad de detener el entrenamiento manualmente.
    *   Barra de progreso y logs en tiempo real.
    *   Gestión del modelo (actualización y eliminación).
*   **Reconocimiento en Tiempo Real**: Identificación de usuarios con indicador de confianza (%).
*   **Modo Detección**: Visualización de detección de rostros sin reconocimiento.
*   **Reportes**: Registro automático de asistencia y exportación a archivos CSV.
*   **Interfaz Gráfica**: GUI moderna y fácil de usar construida con Tkinter.

## 🛠️ Tecnologías Utilizadas

*   **Python 3.9+**
*   **OpenCV (opencv-contrib-python)**: Para algoritmos de visión y reconocimiento facial (LBPH).
*   **NumPy**: Procesamiento numérico de imágenes.
*   **Pillow**: Manejo de imágenes para la interfaz gráfica.
*   **SQLite3**: Base de datos integrada para usuarios y asistencia.
*   **Tkinter**: Biblioteca estándar para la interfaz gráfica.

## 📂 Estructura del Proyecto

```
/face_recognition_system
    ├── dataset/            # Almacena las imágenes de los usuarios (organizado por ID)
    ├── trainer/            # Contiene el modelo entrenado (model.yml)
    ├── modules/            # Código fuente modular
    │   ├── capture.py      # Módulo de captura de datos
    │   ├── training.py     # Lógica de entrenamiento del modelo
    │   ├── recognition.py  # Reconocimiento en tiempo real
    │   ├── detection.py    # Solo detección
    │   ├── database.py     # Gestión de SQLite
    │   ├── utils.py        # Utilidades y manejo de rutas
    │   └── gui.py          # Interfaz gráfica principal
    ├── reports/            # Archivos CSV exportados
    ├── main.py             # Punto de entrada de la aplicación
    ├── requirements.txt    # Dependencias del proyecto
    └── README.md           # Documentación
```

## 🚀 Instalación y Uso

### 1. Prerrequisitos
Asegúrate de tener Python instalado. Se recomienda crear un entorno virtual:

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
```

### 2. Instalar Dependencias
Instala las librerías necesarias ejecutando:

```bash
pip install -r requirements.txt
```

### 3. Ejecutar la Aplicación
Desde la raíz del proyecto (`face_recognition_system`), ejecuta:

```bash
python main.py
```

## 📖 Flujo de Trabajo

1.  **Registrar Usuario**:
    *   Ve a la opción "Registrar Usuario".
    *   Ingresa un ID numérico único y el nombre.
    *   El sistema capturará automáticamente imágenes de tu rostro. Mueve la cabeza ligeramente para variar los ángulos.

2.  **Entrenar Modelo**:
    *   Ve a "Entrenar Modelo".
    *   Pulsa "Entrenar / Actualizar". El sistema procesará las imágenes y generará/actualizará el archivo `model.yml`.
    *   Puedes detener el proceso si es necesario.

3.  **Reconocimiento**:
    *   Selecciona "Reconocimiento".
    *   La cámara se activará. Si el sistema te reconoce (confianza > umbral), mostrará tu nombre y registrará tu asistencia en la base de datos.

4.  **Reportes**:
    *   Visualiza las últimas asistencias en la ventana de reportes o expórtalas a un archivo CSV en la carpeta `/reports`.

## ⚠️ Solución de Problemas Comunes

*   **Error `cv2.face` module not found**: Asegúrate de haber instalado `opencv-contrib-python` y no solo `opencv-python`.
*   **Cámara no abre**: Verifica que ninguna otra aplicación esté usando la cámara.
*   **Modelo no encontrado**: Debes realizar el entrenamiento (Paso 2) al menos una vez antes de usar el reconocimiento.

---
Generado automáticamente por Antigravity AI.
