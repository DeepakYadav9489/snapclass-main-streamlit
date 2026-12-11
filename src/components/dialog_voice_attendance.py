import streamlit as st
from src.database.config import supabase
from src.pipelines.voice_pipeline import process_bulk_audio
from datetime import datetime
import pandas as pd
from src.components.dialog_attendance_result import show_attendance_results

@st.dialog("Voice Attendance")
def voice_attendance_dialog(selected_subject_id):
    st.write("Record audio of students saying I am present. Then AI will recognize the student")

    audio_data = None

    audio_data = st.audio_input("Record classroom audio")

    
    if st.button("Analyze Audio", width='stretch', type='primary'):

        if audio_data is not None:
            audio_bytes = audio_data.read()
        else:
            st.warning("Please record your voice first.")
            st.stop()
        

        with st.spinner("Processing Audio data...."):
            enrolled_res = supabase.table("subject_student").select("*, students(*)").eq('subject_id',selected_subject_id).execute()
            enrolled_students = enrolled_res.data

            if not enrolled_res:
                st.warning("No students enrolled in this course")
                return

            candidates_dict = {
                s['students']['student_id'] : s['students']['voice_embedding']
                for s in enrolled_students if s['students']['voice_embedding']
            }

            if not candidates_dict:
                st.warning("No enrolled student have voice profile registed")

            
            detected_scores = process_bulk_audio(audio_bytes,candidates_dict)

            results = []
            attendance_to_log = []

            current_timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

            for node in enrolled_students:
                student = node['students']
                score = detected_scores.get(student['student_id'], 0.0) or {}
                is_present = score > 0

                results.append({
                    "Name": student["name"],
                    "ID": student['student_id'],
                    "Status": "☑️ Present" if is_present else "❌ Absent",
                    "Score": f"{score:.3f}" if is_present else "-"                
                })

                attendance_to_log.append({
                    'student_id': student['student_id'],
                    'subject_id': selected_subject_id,
                    'timestamp': current_timestamp,
                    'is_present': bool(is_present)
                })

            st.session_state.voice_attendance_results = (pd.DataFrame(results), attendance_to_log)

    if st.session_state.get('voice_attendance_results'):
        st.divider()
        df, logs = st.session_state.voice_attendance_results
        show_attendance_results(df, logs)

