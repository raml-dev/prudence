import re
from typing import List, Dict

class ContextUtils:
    @staticmethod
    def extract_hunks(content: str, patch: str, context_lines: int = 15) -> str:
        """
        Extracts relevant hunks from the content based on the patch.
        Each hunk includes a context window.
        """
        if not patch or not content:
            return ""

        lines = content.splitlines()
        changed_lines = set()
        
        # Parse patch to find changed lines
        current_line = 0
        for line in patch.split('\n'):
            if line.startswith('@@'):
                match = re.search(r'\+(\d+)', line)
                if match:
                    current_line = int(match.group(1))
            elif line.startswith('+') and not line.startswith('+++'):
                changed_lines.add(current_line)
                current_line += 1
            elif line.startswith('-') and not line.startswith('---'):
                pass
            elif line.startswith(' ') or line == '':
                current_line += 1

        if not changed_lines:
            return ""

        # Identify ranges to include (changed lines + context)
        ranges = []
        sorted_changes = sorted(list(changed_lines))
        
        if not sorted_changes:
            return ""

        current_range = [max(1, sorted_changes[0] - context_lines), min(len(lines), sorted_changes[0] + context_lines)]
        
        for line_num in sorted_changes[1:]:
            start = max(1, line_num - context_lines)
            end = min(len(lines), line_num + context_lines)
            
            if start <= current_range[1] + 1:
                current_range[1] = end
            else:
                ranges.append(current_range)
                current_range = [start, end]
        ranges.append(current_range)

        # Build hunk string
        output = []
        for start, end in ranges:
            output.append(f"--- Lines {start}-{end} ---")
            for i in range(start - 1, end):
                if (i + 1) in changed_lines:
                    output.append(f"{i+1:4d} |+ {lines[i]}")
                else:
                    output.append(f"{i+1:4d} |  {lines[i]}")
            output.append("")
            
        return "\n".join(output)

    @staticmethod
    def generate_skeleton(content: str, filename: str) -> str:
        """
        Generates a skeleton of the file (classes and functions signatures).
        """
        lines = content.splitlines()
        skeleton = []
        
        # Simple regex for Python, Go, JS/TS
        patterns = [
            r'^\s*(class\s+\w+)',           # Python/JS Class
            r'^\s*(def\s+\w+\s*\(.*?\)\s*:)', # Python function
            r'^\s*(async\s+)?(function\s+\w+\s*\(.*?\))', # JS function
            r'^\s*(export\s+)?(const|let|var)\s+\w+\s*=\s*\(.*?\)\s*=>', # JS arrow function
            r'^\s*func\s+(\(\w+\s+\*?\w+\)\s+)?\w+\s*\(.*?\)', # Go function
        ]
        
        combined_pattern = "|".join(f"({p})" for p in patterns)
        
        for i, line in enumerate(lines):
            if re.match(combined_pattern, line):
                skeleton.append(f"{i+1:4d} | {line.strip()}")
                
        if not skeleton:
            return "No structural elements found."
            
        return "\n".join(skeleton)
