import streamlit as st
from src.components.header import header_home
from src.components.footer import footer_home
from src.ui.base_layout import style_background_home, style_base_layout
from pathlib import Path


def home_screen():
    header_home()
    style_background_home()
    style_base_layout()


    image_path = Path(__file__).parent.parent / "static"

    teacher_image = image_path/"teacher.png"
    student_image = image_path/"student.png"



    col1, col2 = st.columns(2, gap='large')

    with col1:
        st.header("I ' m Teacher")
        st.image(str(teacher_image), width=150)

        if st.button('Teacher Portal ↗️',type='primary'):
            st.session_state['login-type'] = 'teacher'
            st.rerun()



    with col2:
        st.header("I ' m Student")
        st.image(str(student_image), width=100)
        if st.button('Student Portal ↗️', type='primary'):
            st.session_state['login-type'] = 'student'
            st.rerun()


    footer_home()
    