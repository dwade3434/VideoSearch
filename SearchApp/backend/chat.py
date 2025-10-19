import os
from tkinter import N
import streamlit as st
from twelvelabs import TwelveLabs

client = TwelveLabs(api_key="tlk_25DGG5G319AHB5209Y6R51FATXWG")


INDEX_ID = "68f3da6ef4b07b407a2578dd" 
MODEL_NAME = "Marengo-retrieval-2.7" 

st.title("Twelve Labs Video Search Chat")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask a question about your video index..."):
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    try:
        search_result = client.search.query(
            index_id=INDEX_ID,
            search_options=["visual", "audio"],
            query_text=prompt,
            group_by="video",
            threshold="medium",
            operator="or",
            page_limit=1,
            sort_option="score",
            adjust_confidence_level=0.65
        )
        
        assistant_response = ""
        for item in search_result:
            if item.id and item.clips:  # Grouped by video
                assistant_response += f"Video ID: {item.id}\n\n"
                for clip in item.clips:
                    Score = clip.score
                    Start = clip.start
                    End = clip.end
                    Video_ID = clip.video_id
                    Confidence = clip.confidence
                    Thumbnail_URL = clip.thumbnail_url
                    Transcription = clip.transcription
                    assistant_response += (
                    f"**Confidence**: {Confidence}\n"
                    f"**Clip time**: {Start} to {End}\n"
                    f"**Relevance score**: {Score:.4f}\n"
                    f"**Transcription**: {Transcription}\n"
                    f"**Thumbnail URL**: {Thumbnail_URL}\n\n"
                )
            else:  # Individual clips
                Score = item.score
                Start = item.start
                End = item.end
                Video_ID = item.video_id
                Confidence = item.confidence
                Thumbnail_URL = item.thumbnail_url
                Transcription = item.transcription
                
                assistant_response += (
                    f"**Confidence**: {Confidence}\n"
                    f"**Clip time**: {Start} to {End}\n"
                    f"**Relevance score**: {Score:.4f}\n"
                    f"**Transcription**: {Transcription}\n"
                    f"**Thumbnail URL**: {Thumbnail_URL}\n\n"
                )
        else:
            assistant_response = "No relevant results found for your query."

    except Exception as e:
        assistant_response = f"An error occurred: {e}"

    with st.chat_message("assistant"):
        st.markdown(assistant_response)
    st.session_state.messages.append({"role": "assistant", "content": assistant_response})

    