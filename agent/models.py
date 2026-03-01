from pydantic import BaseModel
from typing import List

class Comment(BaseModel):
    line: int
    severity: int
    body: str

class PrudenceOutput(BaseModel):
    file: str
    comments: List[Comment]
