import cv2
import threading
import time

class FaceDetector:
    def __init__(self):
        self.is_running = False
        self.cap = None

    def start_detection(self, display_callback=None):
        self.is_running = True
        thread = threading.Thread(target=self._detection_loop, args=(display_callback,))
        thread.daemon = True
        thread.start()

    def stop(self):
        self.is_running = False
        if self.cap:
            self.cap.release()

    def _detection_loop(self, display_callback):
        self.cap = cv2.VideoCapture(0)
        face_detector = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

        while self.is_running:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_detector.detectMultiScale(gray, 1.3, 5)
            
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
                
            if display_callback:
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                display_callback(rgb_frame)
                
            time.sleep(0.03)

        self.cap.release()
