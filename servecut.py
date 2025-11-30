import cv2
import mediapipe as mp
import pickle
import os
from collections import deque

STANDARD_HEIGHT = 1080
STANDARD_WIDTH = 720
STANDARD_DIM = (STANDARD_WIDTH, STANDARD_HEIGHT)


def serialize_landmarks(landmarks):
    """Convert MediaPipe landmarks to plain Python data for pickling."""
    return [
        {
            'x': lm.x,
            'y': lm.y,
            'z': lm.z,
            'visibility': lm.visibility,
            'presence': getattr(lm, 'presence', None)
        }
        for lm in landmarks
    ]


mp_pose = mp.solutions.pose
pose = mp.solutions.pose.Pose(
    static_image_mode=False,
    model_complexity=2,
    smooth_landmarks=True,
    enable_segmentation=False,
    min_detection_confidence=0.9,
    min_tracking_confidence=0.9
)

file_name = 'kyrgios.mp4'

if not os.path.exists(file_name):
    print(f"Erro: Arquivo '{file_name}' não encontrado!")
    exit()

# Ensure output folders exist before processing
os.makedirs('serve', exist_ok=True)
os.makedirs('landmarks', exist_ok=True)

cap = cv2.VideoCapture(file_name)

if not cap.isOpened():
    print(f"Erro: Não foi possível abrir o vídeo '{file_name}'!")
    exit()

fps = int(cap.get(cv2.CAP_PROP_FPS))
print(f"FPS do vídeo: {fps}")
fourcc = cv2.VideoWriter_fourcc(*'mp4v')

seconds = 4
frames = deque(maxlen=fps*seconds)
landmarks_frames = deque(maxlen=fps*seconds)
min_visibility = 0.9
out = None

current_frame = 0

condition1_met = condition2_met = condition3_met = False
saque_count = 0
post_condition3_frames = 0
while cap.isOpened():
    ret, frame = cap.read()
    
    if not ret:
        print("Fim do vídeo ou erro na leitura do frame")
        break
        
    current_frame += 1

    frame = cv2.resize(frame, STANDARD_DIM, interpolation=cv2.INTER_AREA)
    
    imagem = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = pose.process(imagem)

    mp.solutions.drawing_utils.draw_landmarks(frame, result.pose_landmarks, mp_pose.POSE_CONNECTIONS)

    if result.pose_landmarks:
        landmarks = result.pose_landmarks.landmark

        landmarks_frames.append(serialize_landmarks(landmarks))
        frames.append(frame)

        wrist_visible = landmarks[mp_pose.PoseLandmark.LEFT_WRIST].visibility > min_visibility
        elbow_visible = landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW].visibility > min_visibility
        shoulder_visible = landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER].visibility > min_visibility

        # check condition 1 => braço esquerdo acima do nariz
        if wrist_visible and landmarks[mp_pose.PoseLandmark.LEFT_WRIST].y < landmarks[mp_pose.PoseLandmark.NOSE].y:
            condition1_met = True

        # check condition 2 => cotovelo direito acima do ombro
        if condition1_met and elbow_visible and shoulder_visible and landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW].y < landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER].y:
            condition2_met = True

        # check condition 3 => cotovelo direito abaixo do ombro
        if condition2_met and elbow_visible and shoulder_visible and landmarks[mp_pose.PoseLandmark.RIGHT_ELBOW].y > landmarks[mp_pose.PoseLandmark.RIGHT_SHOULDER].y:
            condition3_met = True

    if condition3_met == True:
        post_condition3_frames += 1

    # se as 3 condições forem atendidas, grava mais 2 segundos

    if condition1_met and condition2_met and condition3_met and out is None:
        saque_count += 1

        # Usa o formato padrão para o vídeo de saída
        out = cv2.VideoWriter(f'serve/{file_name.split(".")[0]}_{saque_count}.mp4', fourcc, fps, STANDARD_DIM)

    if out is not None:
        if post_condition3_frames >= fps * 2 :
            with open(f'landmarks/landmarks_{file_name.split(".")[0]}_{saque_count}.pickle', 'wb') as f:
                pickle.dump(list(landmarks_frames), f)

            while not len(frames)==0:
                out.write(frames.popleft())

            out.release()
            out = None
            print(f'saque de numero {saque_count} salvo')
            condition1_met = condition2_met = condition3_met = False
            post_condition3_frames = 0


    cv2.imshow('Frame', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print(f"Total de saques detectados: {saque_count}")
