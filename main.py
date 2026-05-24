import cv2
import mediapipe as mp
import math

# Detección de Manos - Mediapipe

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands = 2,
    min_detection_confidence = 0.8, # Confianza mínima para detectar
    min_tracking_confidence = 0.8 # Confianza mínima para el seguimiento
)

mp_draw = mp.solutions.drawing_utils

# Ruta del video y configuración de la camara
video_path = 'gato.mp4'
cap_cat = None
cap = cv2.VideoCapture(0) # Abrir webcam
video_on = False
fist_frames = 0
palm_frames = 0
gesture_threshold = 8

# Función para verificar si dos puntos están cerca en el espacio de la mano

def points_nearby(p1, p2, umbral = 0.1):
    distance = math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)
    return distance < umbral

# Verificar si la mano está en puño cerrado

def Check_fist(lm):
    fingertips = [8, 12, 16, 20]
    palm_base = lm[0] # muñeca
    fingers_close = [points_nearby(lm[p], palm_base, 0.25) for p in fingertips]
    return all(fingers_close)

# Verficar si la palma está completamiente abierta

def Check_open_palm(lm):
    base_fingertips = [(8, 6), (12, 10), (16, 14), (20, 18)] # punta y base de los dedos
    return all([lm[p].y < lm[b].y for p, b in base_fingertips])

# Bucle principal para detección de gestos y control del video

while True:
    ret, frame = cap.read()

    if not ret: break

    frame = cv2.flip(frame, 1) # Efecto Espejo
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(frame_rgb) # Procesar la imagen con MediaPipe

    there_fist = False
    there_palm = False

    # Si se detectan manos, se procesan los gestos
    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            lm = hand_landmarks.landmark

            # Verificar si es un puño o una palma abierta
            if Check_fist(lm):
                there_fist = True
            elif Check_open_palm(lm):
                there_palm = True
        
    # Control del video: Iniciar si detecto puño, detener si detecta palma

    if there_fist:
        fist_frames += 1
        palm_frames = 0
    elif there_palm:
        palm_frames += 1
        fist_frames = 0
    else:
        fist_frames = 0
        palm_frames = 0

    if fist_frames >= gesture_threshold and not video_on:
        cap_cat = cv2.VideoCapture(video_path) # Abrir Video
        if cap_cat.isOpened():
            video_on = True
            fist_frames = 0
            print("Puño detectado! Gato On!")

    elif palm_frames >= gesture_threshold and video_on:
        video_on = False # Detener el video
        palm_frames = 0
        if cap_cat:
            cap_cat.release()
            cap_cat = None
        cv2.destroyWindow("Scubacat")
        print("Palma detectada! Gato Off!")

    # Mostrar el video si está encendido
    if video_on and cap_cat is not None:
        ret_v, frame_cat = cap_cat.read()
        if not ret_v:
            cap_cat.set(cv2.CAP_PROP_POS_FRAMES, 0) # Reiniciar el video
            ret_v, frame_cat = cap_cat.read()
        if ret_v:
            frame_cat = cv2.resize(frame_cat, (400, 400)) # Redimensiona el video
            cv2.imshow("Scubacat", frame_cat) # Mostrar el video
        
    cv2.imshow("Camara Principal", frame) # Mostrar cámara en vivo

    # Salir del bucle si se presiona 'Esc'
    if cv2.waitKey(1) & 0xFF == 27: break

# Liberar recursos
cap.release()
if cap_cat: cap_cat.release()
cv2.destroyAllWindows()