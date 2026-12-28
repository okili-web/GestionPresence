import os, time
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
os.environ["TF_NUM_INTRAOP_THREADS"] = "2"
os.environ["TF_NUM_INTEROP_THREADS"] = "1"

import cv2
from deepface import DeepFace

def log(m): print(m, flush=True)

img = cv2.imread("moi1.jpg")
h, w = img.shape[:2]
if w > 640:
    img = cv2.resize(img, (640, int(h * 640 / w)))

t = time.time()
faces = DeepFace.extract_faces(img_path=img, detector_backend="opencv", enforce_detection=True)
log(f"Détection seule : {time.time()-t:.1f} s")

face = (faces[0]["face"] * 255).astype("uint8")

for model in ["SFace", "ArcFace"]:
    for i in (1, 2):
        t = time.time()
        DeepFace.represent(img_path=face, model_name=model,
                           detector_backend="skip", enforce_detection=False)
        log(f"{model} appel {i} (visage déjà détecté) : {time.time()-t:.1f} s")