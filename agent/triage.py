from enum import Enum
from typing import List, Optional
import os

class ReviewStrategy(Enum):
    SKIP = "SKIP"
    FULL = "FULL"
    SURGICAL = "SURGICAL"
    PATCH_ONLY = "PATCH_ONLY"

class TriageEngine:
    IGNORE_EXTENSIONS = {
        '.lock', '.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', '.pdf', 
        '.zip', '.tar', '.gz', '.mp4', '.mov', '.exe', '.bin'
    }
    
    IGNORE_FILES = {
        'uv.lock', 'package-lock.json', 'yarn.lock', 'poetry.lock', 
        'composer.lock', 'pnpm-lock.yaml', 'Gemfile.lock'
    }

    COMPLEX_EXTENSIONS = {'.py', '.go', '.ts', '.tsx', '.js', '.jsx', '.rs', '.java', '.c', '.cpp', '.h', '.hpp'}

    @classmethod
    def get_strategy(cls, filename: str, line_count: int, patch: Optional[str]) -> ReviewStrategy:
        # 1. Skip logic
        _, ext = os.path.splitext(filename)
        if ext.lower() in cls.IGNORE_EXTENSIONS or filename in cls.IGNORE_FILES:
            return ReviewStrategy.SKIP

        # 2. Patch-only logic for very large files
        if line_count > 1000:
            return ReviewStrategy.PATCH_ONLY

        # 3. Surgical logic for medium/complex files
        if line_count >= 300 or ext.lower() in cls.COMPLEX_EXTENSIONS:
            return ReviewStrategy.SURGICAL

        # 4. Full logic for small files
        return ReviewStrategy.FULL
