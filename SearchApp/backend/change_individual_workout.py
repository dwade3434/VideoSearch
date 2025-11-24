from langchain.tools import tool
from twelvelabs import TwelveLabs
import os

TWELVE_LABS_API_KEY = os.environ.get("TWELVE_LABS_API_KEY")
INDEX_ID = os.environ.get("TwinLabs_Index")
MODEL_NAME = os.environ.get("TwinLabs_Model")

client = TwelveLabs(api_key={TWELVE_LABS_API_KEY})


def change_individual_workout(query: str):
    """Replace workouts assigned to specific days in a plan
    
    Args:

    query: Search terms to looks for

    """
    current_plan = []

    try:
        search_result = client.search.query(
            index_id=INDEX_ID,
            search_options=["visual", "audio"],
            query_text=query,
            group_by="video",
            threshold="medium",
            page_limit=1,
            sort_option="score",
            adjust_confidence_level=0.75
        )
        print(search_result)
        assistant_response = ""
        for item in search_result:
            if item.id and item.clips:  # Grouped by video
                Video_ID += {item.id}
                res_summary = client.analyze(
                video_id=Video_ID,
                #type="summary",
                prompt=f" Referring to the workout routine mentioned in the video, draft me a workout plan for {day}. List the Date - starting with todays date, Day, Video Title and workouts included in the video",
                temperature= 0.2
                )

                print(res_summary.data)

    except Exception as e:
        assistant_response = f"An error occurred: {e}"