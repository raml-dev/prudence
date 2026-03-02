from pydantic import BaseModel, Field
from typing import List, Optional

class Comment(BaseModel):
    line: int
    severity: int
    body: str
    suggestion: Optional[str] = Field(default=None, description="The exact corrected code snippet to suggest, if applicable")

class PrudenceOutput(BaseModel):
    file: str
    comments: List[Comment]
