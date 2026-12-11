import streamlit as st


def header_home():
    logo_url = "https://edufees.in/assets/site/logo.png"

    st.markdown(f"""

                <div style='display:flex; flex-direction:column; align-items:center; justify-content:center; margin-bottom:30px; line-height: 0.2rem'>
                    <img src='{logo_url}' style='height:70px; width:100px;'>
                    <h1 style='text-align:center; color:#E0E3FF; font-weight:100'>SNAP CLASS</h1>
                </div>

                """,unsafe_allow_html=True)

def header_dashboard():
    logo_url = "https://edufees.in/assets/site/logo.png"

    st.markdown(f"""

                <div style='display:flex;  align-items:center; justify-content:center'>
                    <img src='{logo_url}' style='height:70px; width:100px;'>
                    <h2 style='text-align:center; color:black; font-weight:200'>SNAP CLASS</h2>
                </div>

                """,unsafe_allow_html=True)

