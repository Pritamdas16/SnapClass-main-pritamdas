import dlib
import numpy as np
import face_recognition_models
from sklearn.svm import SVC
import streamlit as st

from src.database.db import get_all_students

# lower = stricter. 0.6 is the usual dlib value but it can confuse similar-looking people.
# 0.45 is much safer. If YOU fail to log in, raise it a little (0.50).
RESEMBLANCE_THRESHOLD = 0.45


@st.cache_resource
def load_dlib_models():
    detector = dlib.get_frontal_face_detector()

    sp = dlib.shape_predictor(
        face_recognition_models.pose_predictor_model_location()
    )

    facerec = dlib.face_recognition_model_v1(
        face_recognition_models.face_recognition_model_location()
    )

    return detector, sp, facerec


def get_face_embeddings(image_np):
    detector, sp, facerec = load_dlib_models()
    faces = detector(image_np, 1)

    encodings = []

    for face in faces:
        shape = sp(image_np, face)
        face_descriptor = facerec.compute_face_descriptor(image_np, shape, 1)  # 128 embedding

        encodings.append(np.array(face_descriptor))
    return encodings


def _student_key(student):
    # works with a 'student_id' column or the default 'id' column
    return student.get('student_id', student.get('id'))


@st.cache_resource
def get_trained_model():
    X = []
    y = []

    student_db = get_all_students()

    if not student_db:
        return None

    for student in student_db:
        embedding = student.get('face_embedding')
        if embedding:
            X.append(np.array(embedding))
            y.append(_student_key(student))

    if len(X) == 0:
        return None

    clf = SVC(kernel='linear', class_weight='balanced')

    try:
        clf.fit(X, y)
    except ValueError:
        # happens when only one student is registered (needs 2+ classes)
        pass

    return {'clf': clf, 'X': X, 'y': y}


def train_classifier():
    st.cache_resource.clear()
    model_data = get_trained_model()
    return bool(model_data)


def predict_attendance(class_image_np):
    encodings = get_face_embeddings(class_image_np)

    detected_student = {}

    model_data = get_trained_model()

    if not model_data:
        return detected_student, [], len(encodings)

    clf = model_data['clf']
    X_train = model_data['X']
    y_train = model_data['y']

    all_students = sorted(list(set(y_train)))

    for encoding in encodings:
        if len(all_students) >= 2:
            predicted_id = int(clf.predict([encoding])[0])
        else:
            predicted_id = int(all_students[0])

        student_embedding = X_train[y_train.index(predicted_id)]

        best_match_score = np.linalg.norm(student_embedding - encoding)
        print(f"[face] closest student id {predicted_id}, distance {best_match_score:.2f} "
              f"(limit {RESEMBLANCE_THRESHOLD})")

        if best_match_score <= RESEMBLANCE_THRESHOLD:
            detected_student[predicted_id] = True

    return detected_student, all_students, len(encodings)


def get_match_distances(image_np):
    """DEBUG helper: distance between the face in the photo and every registered student."""
    encodings = get_face_embeddings(image_np)
    model_data = get_trained_model()

    if not encodings or not model_data:
        return []

    return [
        (student_id, float(np.linalg.norm(embedding - encodings[0])))
        for student_id, embedding in zip(model_data['y'], model_data['X'])
    ]