import os
from pymilvus import MilvusClient
from typing import List
from twelvelabs import TwelveLabs
from twelvelabs.indexes import IndexesCreateRequestModelsItem
from twelvelabs.types import VideoSegment
from twelvelabs.embed import TasksStatusResponse

client = TwelveLabs(api_key="tlk_25DGG5G319AHB5209Y6R51FATXWG")
index_name="workout_planner"
index_id="68f3da6ef4b07b407a2578dd"

def create_index(index_name):
    
    try:
        index = client.indexes.create(
            index_name={index_name},
            models=[
                IndexesCreateRequestModelsItem(
                    model_name="marengo2.7",
                    model_options=["visual", "audio"],
                ),
                IndexesCreateRequestModelsItem(
                    model_name="peagesus1.2",
                    model_options=["visual", "audio"],
                ),
            ],
        )
        index_id=index.id
        index_name=index.name
    except Exception as e:
        print(f"Error: {e}")
    print(f"Created index: id={index_id} name={index_name}")
    return index_id, index_name

def list_index():
    
    indexes = client.indexes.list(
        page=1,
        page_limit=5,
        )
    return indexes

def create_embed(url):

    task = client.embed.tasks.create(
    model_name="Marengo-retrieval-2.7",
    # video_file="<YOUR_VIDEO_FILE>",
    video_url={url},
    video_start_offset_sec=0,
    video_end_offset_sec=10,
    video_clip_length=5,
    video_embedding_scope=["clip", "video"]
)
    print(f"Task ID: id={task.id}")

    def on_task_update(task: TasksStatusResponse):
        print(f" Status={task.status}")

    status = client.embed.task.wait_for_done(sleep_interval=5, task_id=task.id)
    print(f"Embedding done: {status.status}")

    task = client.embed.tasks.retrieve(
        task_id=task.id,
        embedding_option=["visual-text", "audio"]
     )

    def print_segments(segments: List[VideoSegment], max_elements: int = 5):
        for segment in segments:
            print(f" embedding_scope={segment.embedding_scope} embedding_options={segment.embedding_option} start_offset_sec={segment.start_offset_sec} end_offset_sec{segment.end_offset_sec}")
            first_few = segment.float_[:max_elements]
            print(f" embeddings: [{', '.join(str(x) for x in first_few)}...] (total: {len(segment.float_)} values)")

    if task.video_embedding is not None and task.video_embedding.segments is not None:
        print_segments(task.video_embedding.segments)

def video_upload_index(index_id, url):
    
    task = client.tasks.create(
        index_id={index_id}, video_url={url})
    task_id=task.id
    return task_id

    def retrieve_indexing_task(task_id):
        retrieved_task = client.tasks.retrieve(task_id={task_id} )
        print(f"Task ID: {retrieved_task.id}")
        print(f"Index ID: {retrieved_task.index_id}")
        print(f"Video ID: {retrieved_task.video_id}")
        print(f"Status: {retrieved_task.status}")
        print("System metadata:")
        print(retrieved_task.system_metadata)
        if retrieved_task.hls:
            print("HLS:")
            print(f"  Video URL: {retrieved_task.hls.video_url}")
            print("  Thumbnail URLs:")
            for url in retrieved_task.hls.thumbnail_urls or []:
                print(f"    {url}")
            print(f"  Status: {retrieved_task.hls.status}")
            print(f"  Updated at: {retrieved_task.hls.updated_at}")
            video_id=retrieved_task.video_id
            return video_id
    
    def on_task_update(task: TasksRetrieveResponse, task_id):
        print(f"  Status={task.status}")
        task = client.tasks.wait_for_done(task_id={task_id}, callback=on_task_update)
        if task.status != "ready":
            raise RuntimeError(f"Indexing failed with status {task.status}")
        print(
            f"Upload complete. The unique identifier of your video is {task.video_id}.")

    def analyze(video_id):
    
        response = client.analyze_stream(
            video_id={video_id},
            prompt="",
            temperature=0.2,
            stream=True
        )

        for chunk in response:
            if hasattr(chunk, 'event_type'):
                if chunk.event_type == "streeam_start":
                    print("Stream started")
                elif chunk.event_type == "text_generation":
                    print(chunk.text, end="")
                elif chunk.event_type == "stream_end":
                    print("\nStream ended")
                    if chunk.metadata:
                        print(f"Metadata: {chunk.metadata}")

def search(query):

    response = client.search.query(
    index_id={index_id},
    search_options=["visual", "audio"],
    query_text={query},
    group_by="video",
    threshold="medium",
    operator="or",
    filter='{"category": "nature"}',
    page_limit=5,
    sort_option="score",
    adjust_confidence_level=0.7
)
    print("Search Results:")

    for item in response:
        if item.id and item.clips:  # Grouped by video
            print(f"Video ID: {item.id}")
            for clip in item.clips:
                print("  Clip:")
                print(f"    Score: {clip.score}")
                print(f"    Start: {clip.start}")
                print(f"    End: {clip.end}")
                print(f"    Video ID: {clip.video_id}")
                print(f"    Confidence: {clip.confidence}")
                print(f"    Thumbnail URL: {clip.thumbnail_url}")
        else:  # Individual clips
            print(f"  Score: {item.score}")
            print(f"  Start: {item.start}")
            print(f"  End: {item.end}")
            print(f"  Video ID: {item.video_id}")
            print(f"  Confidence: {item.confidence}")
            print(f"  Thumbnail URL: {item.thumbnail_url}")
            if item.transcription:
                print(f"  Transcription: {item.transcription}")