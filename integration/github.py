import asyncio
import base64
import re
from typing import List, Dict, Optional
from github import Github, Auth
import httpx

from agent.models import PrudenceOutput

class GitHubProvider:
    def __init__(self, token: Optional[str] = None, app_id: Optional[str] = None, 
                 private_key: Optional[str] = None, installation_id: Optional[str] = None):
        if app_id and private_key and installation_id:
            try:
                if "-----BEGIN" not in private_key:
                    private_key = base64.b64decode(private_key).decode("utf-8")
            except Exception:
                pass
            auth = Auth.AppAuth(app_id=app_id, private_key=private_key).get_installation_auth(int(installation_id))
            self.client = Github(auth=auth)
            self.token = auth.token # Potential issue: installation tokens expire
        elif token:
            auth = Auth.Token(token)
            self.client = Github(auth=auth)
            self.token = token
        else:
            raise ValueError("GitHub credentials missing.")

    async def get_pr_files_metadata(self, repo_name: str, pr_number: int) -> List[Dict]:
        """Fetches file metadata and patches without full content."""
        def sync_fetch():
            repo = self.client.get_repo(repo_name)
            pr = repo.get_pull(pr_number)
            files = pr.get_files()
            return [{
                "filename": f.filename,
                "patch": f.patch,
                "additions": f.additions,
                "deletions": f.deletions,
                "sha": pr.head.sha
            } for f in files]
        
        return await asyncio.to_thread(sync_fetch)

    async def get_file_content(self, repo_name: str, filename: str, ref: str) -> str:
        """Fetches full file content."""
        def sync_fetch():
            repo = self.client.get_repo(repo_name)
            return repo.get_contents(filename, ref=ref).decoded_content.decode("utf-8")
        
        return await asyncio.to_thread(sync_fetch)

    async def post_comment(self, repo_name: str, pr_number: int, file_path: str, line: int, body: str, suggestion: Optional[str] = None):
        """Posts a single comment to a PR."""
        def sync_post():
            repo = self.client.get_repo(repo_name)
            pr = repo.get_pull(pr_number)
            commits = pr.get_commits()
            latest_commit = commits.reversed[0]
            
            formatted_body = f"> 🤖 **Prudence AI**\n> \n> {body}"
            if suggestion:
                formatted_body += f"\n\n```suggestion\n{suggestion}\n```"
            
            pr.create_review_comment(
                body=formatted_body,
                commit=latest_commit,
                path=file_path,
                line=line
            )

        await asyncio.to_thread(sync_post)

def parse_patch_lines(patch: str) -> List[int]:
    if not patch:
        return []
    changed_lines = []
    lines = patch.split('\n')
    current_line = 0
    
    for line in lines:
        if line.startswith('@@'):
            match = re.search(r'@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@', line)
            if match:
                current_line = int(match.group(1))
        elif line.startswith('+') and not line.startswith('+++'):
            changed_lines.append(current_line)
            current_line += 1
        elif line.startswith('-') and not line.startswith('---'):
            pass
        elif line.startswith(' ') or line == '':
            current_line += 1
            
    return changed_lines
