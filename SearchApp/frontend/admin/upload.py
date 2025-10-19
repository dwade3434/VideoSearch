import streamlit as st
import os
import sys

parent_dir = os.path.dirname('C:/Users/hotbo/source/repos/VideoSearch/SearchApp')

sys.path.insert(0, parent_dir)

from SearchApp.backend import VideoSearch

st.title=("Dataset Modification")

with st.form("create"):
    st.write("Create an index")
    index_name = st.text_input("id")
    submitted = st.form_submit_button("Create")
    if submitted:
        VideoSearch.create_index(index_name)

with st.form("upload"):
    st.write("Upload New Video")
    index_id = st.text_input("id")
    url = st.text_input("url")
    submitted = st.form_submit_button("Upload")
    if submitted:
        VideoSearch.video_upload_index(index_id, url)