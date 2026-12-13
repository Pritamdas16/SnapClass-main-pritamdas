import streamlit as st


def brand_logo():
    st.markdown("""
        <div class="brand">
            <div class="brand-logo">🎓</div>
            <div class="brand-name">SNAP<br>CLASS</div>
        </div>
    """, unsafe_allow_html=True)


def header_dashboard(show_back=True):
    # dashboard pages show only the logo (they have their own Logout button)
    if not show_back:
        brand_logo()
        return

    col1, col2 = st.columns([3, 2], vertical_alignment="center")

    with col1:
        brand_logo()

    with col2:
        if st.button("Go back to Home", key="go_home", type="secondary",
                     icon=":material/arrow_back:"):
            st.session_state['login_type'] = None
            st.rerun()