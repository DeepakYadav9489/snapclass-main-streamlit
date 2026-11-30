import streamlit as st
from src.ui.base_layout import style_background_dashbord, style_base_layout

def student_screen():
    style_background_dashbord()
    style_base_layout()
    
    st.markdown("weclome to student screen")