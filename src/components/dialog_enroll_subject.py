import streamlit as st
from src.database.config import supabase
import time
from src.database.db import enroll_student_to_subject

@st.dialog("Enroll in Subject")
def enroll_subject_dialog():
    st.write("Enter the subject code provided by our teacher to enroll")
    join_code = st.text_input("Enter Subject Code", placeholder="AI205")

    if st.button("Enroll now", type='primary', width='stretch'):
        res = supabase.table("subjects").select("subject_id, name, subject_code").eq('subject_code', join_code).execute()
        if res.data:
            subject = res.data[0]
            subject_id = subject['subject_id']
            student_id = st.session_state.student_data['student_id']

            check = supabase.table("subject_student").select('*').eq("student_id", student_id).eq("subject_id",subject_id).execute()

            if check.data:
                st.warning("your are already enrolled in this program")
            else:
                enroll_student_to_subject(student_id, subject_id)
                st.success("Enrolled SuccessFull!")
                time.sleep(2)
                st.rerun()

        else:
            st.warning("Please enter valid subject code")

