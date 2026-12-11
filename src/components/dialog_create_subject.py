import streamlit as st
from src.database.db import create_subject

@st.dialog("Create New Subject")
def create_subject_dialog(teacher_id):
    st.write("Enter the details of the new subject")
    sub_code = st.text_input("Subject Code", placeholder="CS101")
    sub_name = st.text_input("Subject Name", placeholder="Basic of AI")
    sub_section = st.text_input("section", placeholder='A')

    if st.button("Create Subject Now", width='stretch', type='primary'):
        if sub_code and  sub_name and sub_section:
            try:
                create_subject(sub_code, sub_name, sub_section, teacher_id)
                st.toast("Subject Created Sucessfull!!")
                st.rerun()
            except Exception as e:
                st.error(f"Error: {str(e)}")

        else: 
            st.warning("Please fill all the fields")

