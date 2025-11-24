from twelvelabs import TwelveLabs
from langchain.tools import tool
import os

TWELVE_LABS_API_KEY = os.environ.get("TWELVE_LABS_API_KEY")
INDEX_ID = os.environ.get("TwinLabs_Index")
MODEL_NAME = os.environ.get("TwinLabs_Model")

client = TwelveLabs(api_key=TWELVE_LABS_API_KEY)


@tool
def analyze_video(query: str, video_id: str):
    """ Analyze the contents of a video

    Args:

    query: Search terms to looks for
    video_id: ID of video to be analyzed

    """

    res_summary = client.analyze(
    video_id=video_id,
    prompt=query,
    temperature= 0.2
)

    return res_summary.data
