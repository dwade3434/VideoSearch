import streamlit as st

st.header=("Workout Planner")

row1 = st.columns(7)
row2 = st.columns(7)
row3 = st.columns(7)
row4 = st.columns(7)

for col in row1 + row2 + row3 + row4:
    tile = col.container(hieght=120)
    tile.title(":balloon:")
