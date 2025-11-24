from langchain.tools import tool
from twelvelabs import TwelveLabs
import os
from pydantic import Field, BaseModel
from typing import List, Optional, Union, Literal
from langchain_core.tools import StructuredTool
from langchain_core.messages import BaseMessage
from pydantic import BaseModel, Field
from numpy import random
import streamlit as st
from langgraph.graph import StateGraph, START, END
from tools.graphs import workout_graph
from dotenv import load_dotenv

load_dotenv()

TWELVE_LABS_API_KEY = os.environ.get("TWELVE_LABS_API_KEY")
INDEX_ID = os.environ.get("TwinLabs_Index")
MODEL_NAME = os.environ.get("TwinLabs_Model")


client = TWELVE_LABS_API_KEY
#Day = Literal["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

class WorkoutClass(BaseModel):
    goal: Optional[str] = Field(default=None, description="Workout goal or focus area (e.g. strength, cardio).")
    #rest_days: Optional[str] = Field(default=None, description="Rest days in the workout plan")
    

def generate_workout_plan(rest_days: str) -> list[WorkoutClass]:
    """Fetches video-based workout plan using TwelveLabs.
    args:
    
    goal: Workout goal or focus area (e.g. strength, cardio).
    rest_days: Rest days in the workout plan.

    """


    days = [
        {"day": "Sunday", "exercise1": "", "exercise2": ""},
        {"day": "Monday", "exercise1": "", "exercise2": ""},
        {"day": "Tuesday", "exercise1": "", "exercise2": ""},
        {"day": "Wednesday", "exercise1": "", "exercise2": ""},
        {"day": "Thursday", "exercise1": "", "exercise2": ""},
        {"day": "Friday", "exercise1": "", "exercise2": ""},
        {"day": "Saturday", "exercise1": "", "exercise2": ""}
        ]
    push = ["chest", "legs", "triceps", "shoulders"]
    pull = ["back", "biceps", "abs"]

    counts = {ex: 0 for ex in push + pull}

    plan_info = []
    plan_data = []
    print(rest_days)

    for item in days:
        day = item["day"]

        if day not in rest_days:
        
            # choose available exercises (usage < 2)
            available_push = [ex for ex in push if counts[ex] < 2]
            available_pull = [ex for ex in pull if counts[ex] < 2]

            # If no exercise available, stop assigning
            if not available_push or not available_pull:
                break

            exercise1 = random.choice(available_push)
            exercise2 = random.choice(available_pull)

            # update counts
            counts[exercise1] += 1
            counts[exercise2] += 1

            # remove if reached limit
            if counts[exercise1] >= 2:
                push.remove(exercise1)
            if counts[exercise2] >= 2:
                pull.remove(exercise2)

            plan_info.append({
                "day": day,
                "exercise1": exercise1,
                "exercise2": exercise2
            })

    for item in plan_info:
        try:
            search_result = client.search.query(
                index_id=INDEX_ID,
                search_options=["visual", "audio"],
                query_text=f"Find a workout video for {item['exercise1']} and {item['exercise2']}.",
                group_by="video",
                threshold="high",
                page_limit=1,
            )
            for video in search_result:
                day = item["day"] 
                video_id = video.id
                data = {"day": day, "video_id": video_id}
            plan_data.append(data)
        except Exception as e:
            return [f"Error: {e}"]
        
    return plan_data


def workout(goal: str):
    """Generate a workout plan that focuses on the users' goal. 
    
    Be sure to include rest days for the plan.
    
    """
    last_message = st.session_state.messages[-1]['content']
    #workout_flow = workout_graph.ainvoke({goal: goal})

    plan = generate_workout_plan(goal)
    print(plan)

    output = []

    for item in plan:
        video=item['video_id']
        res = client.summarize(
            video_id=video,
            type="summary",
            prompt=f"Summarize the workout for {item['day']} for {item['video_id']}.",
            temperature=0.2,
        )
        output.append(f"{item['day']}:\n{res.summary}")
    return "\n\n".join(output)


workout_tool = StructuredTool.from_function(
    func=workout,
    name="WorkoutTool",
    args_schema=WorkoutClass,
    description="Generate a video-based workout plan using TwelveLabs.",
    return_direct=False,
)

