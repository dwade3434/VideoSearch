import os
import requests
from langchain_core.tools import StructuredTool
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()
USDA_API_KEY = os.environ.get("USDA_API_KEY")


class Nutrients(BaseModel):
    query: str = Field(description="Nutrition request")


def nutrient_tracker(query: str) -> str:
    """Fetch nutrient data for foods from USDA FoodData Central API."""
    

    #api_key = USDA_API_KEY
    print(USDA_API_KEY)
    url = "https://api.nal.usda.gov/fdc/v1/foods/search"
    headers = {"Content-Type": "application/json"}
    params = {"query": query, "api_key": USDA_API_KEY, "dataType": ["Survey (FNDDS)"]}

    response = requests.get(url, headers=headers, params=params)
    if response.status_code != 200:
        return f"Error {response.status_code}: {response.text}"

    result = response.json()
    if not result.get("foods"):
        return f"No results found for {query}."

    nutrients = []
    for food in result["foods"][:3]:
        desc = food.get("description", "Unknown food")
        nutrients.append(f"\n{desc}:")
        for n in food.get("foodNutrients", []):
            name = n.get("nutrientName")
            value = n.get("value")
            units = n.get("unitName")
            nutrients.append(f"  {name}: {value} {units}")
    return "\n".join(nutrients)


nutrient_tool = StructuredTool.from_function(
    func=nutrient_tracker,
    name="NutrientTool",
    args_schema=Nutrients,
    description="Fetches nutrient data for foods from the USDA FoodData Central API.",
    return_direct=False,
)
        

