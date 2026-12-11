import dlib
import numpy as np
import face_recognition_models
from sklearn.svm import SVC
import streamlit as st
from src.database.db import get_all_students

@st.cache_resource
def load_dlib_models():
    detector = dlib.get_frontal_face_detector()

    sp = dlib.shape_predictor(
        face_recognition_models.pose_predictor_model_location()
    )

    facerec =  dlib.face_recognition_model_v1(
        face_recognition_models.face_recognition_model_location()
    )

    return detector, sp, facerec

def get_face_embeddings(image_np):
    detector, sp, facerec = load_dlib_models()

    faces = detector(image_np, 1)

    encodings = []

    for face in faces:
        shape = sp(image_np, face) # landmark
        face_descriptor = facerec.compute_face_descriptor(image_np, shape, 1) # 128 embeding

        encodings.append(np.array(face_descriptor))

    return encodings


@st.cache_resource
def get_train_model():
    X = []
    y = []

    student_db = get_all_students()

    if not student_db:
        return None

    for student in student_db:
        embedding = student.get('face_embedding')
        embedding = np.asarray(embedding, dtype=np.float64)

        if embedding.shape != (128,):
            continue

        X.append(embedding)    
        y.append(student.get('student_id'))

    if len(X) == 0:
        return None

    X = np.asarray(X)
    y = np.asarray(y)

    clf = None

    if len(np.unique(y)) >= 2:
        clf = SVC(
            kernel='linear',
            class_weight='balanced',
            probability=True
        )

        clf.fit(X,y)

    return {'clf':clf, 'X':X, 'y':y} 


def train_classifier():
    get_train_model.clear()
    model_data  = get_train_model()
    return bool(model_data)

def predict_attendance(class_img_np):
    encodings = get_face_embeddings(class_img_np)

    detected_student = {}

    model_data = get_train_model()


    if not model_data :
        return detected_student, [], len(encodings)


    X_train = model_data['X']
    y_train = model_data['y']
    clf = model_data['clf']

    all_student = sorted(list(set(y_train)))

    for encoding in encodings:
        if clf is not None:
            predicted_id = clf.predict([encoding])[0]
        else:
            predicted_id = all_student[0]

        student_embeddings = X_train[y_train == predicted_id]

        distances = np.linalg.norm(
            student_embeddings - encoding,
            axis=1
        )

        best_match_score = np.min(distances)

        resemblance_threshold = 0.6

        if best_match_score <= resemblance_threshold:
            detected_student[predicted_id] = True

    return detected_student, all_student, len(encodings)