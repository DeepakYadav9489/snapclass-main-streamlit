import streamlit as st
from src.ui.base_layout import style_background_dashbord, style_base_layout

def teacher_screen():
    style_background_dashbord()
    style_base_layout()
    
    st.write("weclome to teacher screen")