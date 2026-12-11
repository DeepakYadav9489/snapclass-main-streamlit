import streamlit as st
import textwrap

def subject_card(name, code, section, stats=None, footer_callback=None):
    html = f"""
                <div style= "background-color:white; border: 1px solid black; padding:25px; border-radius:20px; border-left: 8px solid #EB459E; margin-bottom:20px">
                    <h3 style = "margin:0; color: #1e293b; font-size: 1.5rem;">{name}</h3>
                    <p style = "color:#64748b; margin:10px 0px;">Code : <span style = "background:#E0E3FF; color:#5865F2"> {code} </span> | Section : {section} </p>

                
            
           """

    if stats:
        html += """
                <div style = "display:flex; gap:8px; flex-wrap:wrap">
                """

        for icon, label, value in stats:
            html += f""" 
                        <div style="background-color: #EB459E10; padding: 5px 12px; border-radius: 12px; font-size: 0.9rem"> 
                           {icon} <b>{value}</b> {label} 
                        </div>  
                    """
        html += """</div>"""


    html += """</div>"""

    st.html(html)

    if footer_callback:
        footer_callback()