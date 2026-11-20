import streamlit as st


def footer_home():

    logo_url = "https://i.ibb.co/0pj226J7/pritam-logo.png"

    st.markdown(f"""
         <div style="margin-top:2rem; display:flex; gap:6px;
                     justify-content:center; align-items:center">
             <p style="margin:0; color:white; font-weight:700;
                       white-space:nowrap;">Created with ❤️ by</p>
             <img src="{logo_url}" style="max-height:25px; width:auto;" />
         </div>
    """, unsafe_allow_html=True)