import cv2
import numpy as np
from django.conf import settings
from deepface import DeepFace

from .models import FaceEmbedding

MODEL_NAME = "ArcFace"
DETECTOR = "opencv"


def image_to_array(uploaded_file):
    data = np.frombuffer(uploaded_file.read(), np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Image illisible.")
    h, w = img.shape[:2]
    if w > 640:
        img = cv2.resize(img, (640, int(h * 640 / w)))
    return img


def compute_embedding(img):
    """Renvoie le vecteur du visage le plus grand. Lève ValueError si aucun visage."""
    faces = DeepFace.represent(
        img_path=img, model_name=MODEL_NAME,
        detector_backend=DETECTOR, enforce_detection=True,
    )
    faces.sort(key=lambda f: f["facial_area"]["w"] * f["facial_area"]["h"], reverse=True)
    return faces[0]["embedding"]



def best_match(embedding, organization):
    """Cherche le membre le plus proche, uniquement dans cette organisation."""
    qs = FaceEmbedding.objects.filter(
        member__organization=organization, member__is_active=True,
        is_active=True, model_name=MODEL_NAME,
    ).select_related("member")
    rows = list(qs)
    if not rows:
        return None, None
    matrix = np.array([r.vector for r in rows], dtype=float)
    q = np.array(embedding, dtype=float)
    sims = (matrix @ q) / (np.linalg.norm(matrix, axis=1) * np.linalg.norm(q))
    distances = 1 - sims  # distance cosinus
    i = int(np.argmin(distances))
    return rows[i].member, float(distances[i])