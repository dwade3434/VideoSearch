from langgraph.graph import START, END, StateGraph
from pydantic import Field, BaseModel
from typing import List, Optional, TypedDict, Union, Literal
import streamlit as st
import asyncio

class WorkoutPlan(TypedDict):
    goal: Optional[str] = Field(default=None, description="Workout goal or focus area (e.g. strength, cardio).")
    rest_days: Optional[str] = Field(default=None, description="Rest days in the workout plan")



def get_goals(state: WorkoutPlan) -> WorkoutPlan:
    
    inputs = st.chat_message("assistant")
    inputs.write("Sure, I can help you with your workout plan.")
    last_message = st.session_state.messages[-1]['content']

    if "goal" not in last_message:
      options = ["Strength", "Weight Loss", "Lean Muscle", "Endurance"]
      goal = st.pills("Could you please specify your workout goal", options, selection_mode="multi")
      #await asyncio.sleep(3)
      inputs.write(f"You selected {goal} as your workout goal")


def get_rest_days(state: WorkoutPlan) -> WorkoutPlan:

    inputs = st.chat_message("assistant")
    inputs.write("It is important to rest properly during your workout plan.")
    last_message = st.session_state.messages[-1]['content']

    if "rest days" not in last_message:
       options = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
       rest_days = st.pills("What days would you like to choose for rest days", options, selection_mode="multi")
       #await asyncio.sleep(3)
       inputs.write(rest_days)
 

workout_graph = (StateGraph(state_schema=WorkoutPlan)
    .add_node("node1", get_goals)
    .add_node("node2", get_rest_days)
    .add_edge(START, "node1")
    .add_edge("node1", "node2")
    .add_edge("node2", END)
    .compile())
