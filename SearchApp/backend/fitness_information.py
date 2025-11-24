from tavily import TavilyClient
import os
import sys
from langchain.tools import tool

parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'SearchApp'))

sys.path.insert(0, parent_dir)
from tools.env import Tavily_Key


client = TavilyClient(api_key=Tavily_Key)

@tool("Internet Search", description="Search the internet for information")
def fitness_information(query: str):
    """Give conversational response to general fitness questions
    
    Args:

    query: Search terms to looks for

    """
    response = client.search(
    query=query,
    include_answer = "advanced",
    search_depth="advanced",
    include_domains=["https://www.healthline.com/fitness"],
    exclude_domains=["*.com"]
)
    return response