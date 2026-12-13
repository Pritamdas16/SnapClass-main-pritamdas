import streamlit as st


def subject_card(name, code, section, stats=None, footer_callback=None):
    html = (
        '<div style="background:white; padding:25px 28px; border-radius:20px; '
        'border:1px solid #111; margin-bottom:14px;">'
        f'<h3 style="margin:0 0 6px 0; color:#1e293b; font-size:1.5rem; font-weight:700;">{name}</h3>'
        '<p style="color:#64748b; margin:16px 0; font-size:1.05rem;">Code : '
        f'<span style="background:#E0E3FF; color:#5865F2; padding:3px 10px; border-radius:6px;">{code}</span>'
        f' | Section : {section}</p>'
    )

    if stats:
        html += '<div style="display:flex; gap:10px; flex-wrap:wrap;">'
        for icon, label, value in stats:
            html += (
                '<div style="background:#FCEBF3; padding:6px 14px; border-radius:14px; '
                f'font-size:0.95rem; color:#1e293b;">{icon} <b>{value}</b> {label}</div>'
            )
        html += '</div>'

    html += '</div>'

    st.markdown(html, unsafe_allow_html=True)

    if footer_callback:
        footer_callback()