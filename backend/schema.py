from typing import List, Literal, Optional
from pydantic import BaseModel

Conf = Literal["high", "medium", "low"]
Src = Literal["spoken", "visual", "both", "estimate"]


class Ingredient(BaseModel):
    item: str
    spoken_phrase: str
    spoken_phrase_en: str = ""
    estimated_amount: str
    source: Src = "spoken"
    timestamp_sec: float = 0
    confidence: Conf = "medium"


class Step(BaseModel):
    step_number: int
    timestamp_sec: float
    instruction: str
    spoken_cue: str = ""
    spoken_cue_en: str = ""
    visual_state: str = ""
    frame_keys: List[str] = []
    source: Src = "spoken"
    confidence: Conf = "medium"
    safety_note: Optional[str] = None


class Recipe(BaseModel):
    title: str
    detected_languages: List[str] = []
    duration_sec: float = 0
    ingredients: List[Ingredient]
    steps: List[Step]
    warnings: List[str] = []
