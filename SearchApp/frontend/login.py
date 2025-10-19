import streamlit as st

if "role" not in st.session_state:
    st.session_state.role = None

ROLES = [None, "Fitpass", "Premium", "Admin"]

def login():

    st.header("Log In")
    role = st.selectbox("Choose your role", ROLES)

    if st.button("Log In"):
        st.session_state.role = role
        st.rerun()

def logout():

    st.header("Log Out")
    role = st.selectbox("Choose your role", ROLES)

    if st.button("Log Out"):
        st.session_state.role = role
        st.rerun()

role = st.session_state.role

logout_page = st.Page(logout, title="Log Out", icon=":material/logout:")
settings = st.Page("settings.py", title="Settings", icon=":material/settings:")

fitpass_profile = st.Page(
"fitpass/fitpass_profile.py",
title="Profile",
icon=":material/help:",
default=(role == "Fitpass"),
)
fitpass_planner = st.Page(
    "fitpass/fitpass_planner.py", title="Workout Planner", icon=":material/bug_report:"
)

premium_profile = st.Page(
"premium/premium_profile.py",
title="Profile",
icon=":material/healing:",
default=(role == "Premium"),
)
premium_planner = st.Page(
    "premium/premium_planner.py", title="Workout Planner", icon=":material/handyman:"
)

admin_1 = st.Page(
"admin/admin_1.py",
title="Admin 1",
icon=":material/person_add:",
default=(role == "Admin"),
)
admin_2 = st.Page(
    "admin/admin_2.py", title="Admin 2", icon=":material/security:"
)
upload = st.Page(
    "admin/upload.py", title="Upload", icon=":material/security:"
)

account_pages = [logout_page, settings]
fitpass_pages = [fitpass_profile, fitpass_planner]
premium_pages = [premium_profile, premium_planner]
admin_pages = [admin_1, admin_2, upload]

st.title("Workout Planner")

page_dict = {}

if st.session_state.role in ["Fitpass", "Admin"]:
    page_dict["Fitpass"] = fitpass_pages
if st.session_state.role in ["Premium", "Admin"]:
    page_dict["Premium"] = premium_pages
if st.session_state.role == "Admin":
    page_dict["Admin"] = admin_pages

if len(page_dict) > 0:
    pg = st.navigation({"Account": account_pages} | page_dict)

else:
    pg = st.navigation([st.Page(login)])
    pg.run()