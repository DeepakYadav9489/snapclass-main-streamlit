import streamlit as st
from src.ui.base_layout import style_background_dashbord, style_base_layout
from src.components.header import header_dashboard
from src.components.footer import footer_dashboard
import numpy as np
from PIL import Image
from src.pipelines.face_pipeline import predict_attendance, get_face_embeddings , train_classifier
from src.pipelines.voice_pipeline import get_voice_embedding
from src.database.db import get_all_students, create_student, get_student_subjects, get_student_attendance, unenroll_student_to_subject
import time
from src.components.dialog_enroll_subject import enroll_subject_dialog
from src.components.subject_card import subject_card


def student_dashboard():
    student_data = st.session_state.student_data
    student_id = student_data['student_id']
    
    col1, col2 = st.columns(2, vertical_alignment='center', gap='xxlarge')
    
    with col1:
        header_dashboard()
            
    with col2:
        st.subheader(f""" Welcome {student_data['name']}""")
        if st.button("Logout", shortcut="Ctrl+E", type='secondary', key='loginbackbtn'):
            st.session_state.is_logged_out = False
            del st.session_state.student_data
            st.rerun() 
    
    st.space()

    c1, c2 = st.columns(2)

    with c1:
        st.button("Your Enrolled Subjects")
    with c2:
        if st.button("Enroll in Subjects", width='stretch', type='primary'):
            enroll_subject_dialog()

    st.divider()

    with st.spinner("loading enrolled subject...."):
        subjects = get_student_subjects(student_id)
        logs = get_student_attendance(student_id)

        if not subjects:
            st.info("you are not enrolled in any courses")

        stats_map = {}

        for log in logs:
            sid = log['subject_id']

            if sid not in stats_map:
                stats_map[sid] = {'total':0, 'attended':0}

            stats_map[sid]['total'] += 1

            if log.get("is_present"):
                stats_map[sid]['attended'] += 1


        cols = st.columns(2)
        for i, sub_node in enumerate(subjects):
            sub = sub_node['subjects']
            sid = sub["subject_id"]

            def unenroll_btn():
                if st.button("unenroll from this program", icon=':material/delete_forever:'):
                    unenroll_student_to_subject(student_id,sid)
                    st.toast(f"unenroll from {sub['name']} successfull!")
                    st.rerun()

            stats = stats_map.get(sid, {'total':0, 'attended':0})
            with cols[i % 2]:
                subject_card(
                    name = sub['name'],
                    code = sub['subject_code'],
                    section = sub['section'],
                    stats = [
                        ('📅', 'Total', stats['total']),
                        ('☑️', 'Attended', stats['attended'])
                    ],
                    footer_callback= unenroll_btn
                )





    

def student_screen():
    style_background_dashbord()
    style_base_layout()

    if "show_registration" not in st.session_state:
        st.session_state.show_registration = False


    if 'student_data' in st.session_state:
        student_dashboard()
        return

    col1, col2 = st.columns(2, vertical_alignment='center', gap='xxlarge')
        
    with col1:
        header_dashboard()
        
    with col2:
        if st.button("Go back to home", shortcut="Ctrl+H", type='secondary', key='loginbackbtn'):
            st.session_state['login-type'] = None
            st.rerun() 
    
    st.header("Login using FaceID", text_alignment='center')
    st.space()
    st.space()
    

    photo_source = st.camera_input("Position your face in center")

    if photo_source is None:
        st.session_state.face_scan_done = False

    elif not st.session_state.face_scan_done:
        image = np.array(Image.open(photo_source))

        st.session_state.captured_image = image
        st.session_state.face_scan_done = True

        with st.spinner("AI is Scanning..."):
            detected, all_ids, num_face = predict_attendance(image)

        if num_face == 0:
            st.warning("Face not found!")

        elif num_face >= 2:
            st.warning("Multiple faces found!")

        else:
            student = None

            if detected:
                student_id = list(detected.keys())[0]

                all_students = get_all_students()

                student = next(
                    (s for s in all_students
                    if s['student_id'] == student_id),
                    None
                )

            if student:
                st.session_state.student_data = student
                st.session_state.user_role = "student"
                st.session_state.is_logged_in = True

                st.toast(f"Welcome back {student['name']}")
                time.sleep(2)
                st.rerun()

            else:
                st.session_state.show_registration = True
                st.rerun()

    if st.session_state.show_registration:
        st.warning("face don't recognized! Might be new student!")
        time.sleep(3)
        with st.container(border=True):

            st.header("Register New Profile")

            new_name = st.text_input(
                "Enter Name",
                placeholder="Aditi Mishra"
            )

            st.header("Optional : Voice Enrollment")

            audio_data = st.audio_input("Record a short phrase")
            st.space()
            if st.button("Create Profile", type="primary"):

                if not new_name.strip():
                    st.warning("Please enter your name!")

                elif "captured_image" not in st.session_state:
                    st.error("Please capture your photo again!")

                else:
                    with st.spinner("Creating Profile..."):

                        image = st.session_state.captured_image

                        encodings = get_face_embeddings(image)

                        if len(encodings) > 0:

                            face_emb = encodings[0].tolist()

                            voice_emb = None

                            if audio_data is not None:
                                with st.spinner("Generating voice embedding..."):
                                    voice_emb = get_voice_embedding(audio_data.getvalue())

                                if voice_emb is None:
                                    st.error("Voice embedding generation failed!")
                                    st.stop()

                                st.success(f"Voice embedding generated: {len(voice_emb)} values")

                            response_data = create_student(
                                new_name.strip(),
                                face_emb,
                                voice_emb
                            )
                            
                            if response_data:
                                train_classifier()

                                st.session_state.student_data = response_data
                                st.session_state.user_role = "student"
                                st.session_state.is_logged_in = True
                                st.session_state.show_registration = False

                                st.toast("Profile created successfully!")
                                time.sleep(2)
                                st.rerun()

                        else:
                            st.error("Could not capture facial features.")

    footer_dashboard()
    
    