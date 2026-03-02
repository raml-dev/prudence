from github import Github, Auth
from typing import List, Dict
import base64
import re

from agent.models import PrudenceOutput

def parse_patch_lines(patch: str) -> List[int]:
    if not patch:
        return []
    changed_lines = []
    lines = patch.split('\n')
    current_line = 0
    
    for line in lines:
        if line.startswith('@@'):
            # Match @@ -...,... +start,... @@
            match = re.search(r'@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@', line)
            if match:
                current_line = int(match.group(1))
        elif line.startswith('+') and not line.startswith('+++'):
            changed_lines.append(current_line)
            current_line += 1
        elif line.startswith('-') and not line.startswith('---'):
            pass # deleted line, doesn't advance new file line counter
        elif line.startswith(' ') or line == '':
            current_line += 1
            
    return changed_lines

class GitHubProvider:
    _instance: Github = None

    @classmethod
    def initialize(cls, token: str = None, app_id: str = None, private_key: str = None, installation_id: str = None):
        if cls._instance is None:
            if app_id and private_key and installation_id:
                # If private_key is base64 encoded, decode it
                try:
                    if "-----BEGIN" not in private_key:
                        private_key = base64.b64decode(private_key).decode("utf-8")
                except Exception:
                    pass
                
                auth = Auth.AppAuth(app_id=app_id, private_key=private_key).get_installation_auth(int(installation_id))
                cls._instance = Github(auth=auth)
            elif token:
                auth = Auth.Token(token)
                cls._instance = Github(auth=auth)
            else:
                raise ValueError("Either GITHUB_TOKEN or (GITHUB_APP_ID, GITHUB_PRIVATE_KEY, GITHUB_INSTALLATION_ID) must be provided.")
            
    @classmethod
    def get_client(cls) -> Github:
        if cls._instance is None:
            raise ValueError("GitHub client is not initialized.")
        return cls._instance

    @classmethod
    def get_pr_files(cls, repo_name: str, pr_number: int) -> List[Dict[str, str]]:
        client = cls.get_client()
        repo = client.get_repo(repo_name)
        pr = repo.get_pull(pr_number)
        files = pr.get_files()
        
        result = []
        for file in files:
            # Decode file content
            try:
                raw_content = repo.get_contents(file.filename, ref=pr.head.sha).decoded_content.decode("utf-8")
                # Add line numbers to the content to help the LLM identify lines correctly
                lines = raw_content.splitlines()
                file_content = "\n".join(f"{i+1:4d} | {line}" for i, line in enumerate(lines))
            except Exception:
                continue # Skip if file cannot be read (e.g. deleted or binary)
                
            changed_lines = parse_patch_lines(file.patch)
            
            result.append({
                "filename": file.filename,
                "content": file_content,
                "changed_lines": changed_lines
            })
        return result
    
    @classmethod
    def comment_pr_file(cls, repo_name: str, pr_number: int, comments: List[PrudenceOutput]):
        if comments is not None and len(comments) > 0:
            client = cls.get_client()
            repo = client.get_repo(repo_name)
            pr = repo.get_pull(pr_number)
            
            # We need the latest commit to attach review comments
            commits = pr.get_commits()
            latest_commit = commits.reversed[0]
            
            for output in comments:
                for comment in output.comments:
                    formatted_body = f"> 🤖 **Prudence AI**\n> \n> {comment.body}"
                    
                    if comment.suggestion:
                        formatted_body += f"\n\n```suggestion\n{comment.suggestion}\n```"
                    
                    try:
                        pr.create_review_comment(
                            body=formatted_body,
                            commit=latest_commit,
                            path=output.file,
                            line=comment.line
                        )
                    except Exception as e:
                        print(f"Failed to post comment on {output.file} line {comment.line}: {e}")
