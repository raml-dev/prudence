import asyncio
import logging
from typing import AsyncGenerator, List, Dict

from google.adk.agents import Agent, BaseAgent
from google.adk.agents.invocation_context import InvocationContext
from google.adk.events import Event
from google.genai import types

from agent.models import PrudenceOutput
from agent.prompts import SYSTEM_PROMPT, FILE_ANALYSIS_PROMPT, HUNK_ANALYSIS_PROMPT
from agent.triage import TriageEngine, ReviewStrategy
from agent.context_utils import ContextUtils
from integration.github import GitHubProvider, parse_patch_lines

logger = logging.getLogger(__name__)

class PrudenceEngine(BaseAgent):
    def __init__(self, name: str, config, github_provider: GitHubProvider):
        super().__init__(name=name)
        self.config = config
        self.github = github_provider
        self.semaphore = asyncio.Semaphore(3) # Max 3 concurrent LLM calls
        
        # Internal LLM agent for reviews
        self.reviewer = Agent(
            name="reviewer",
            model=config.model or "gemini-2.0-flash",
            instruction=SYSTEM_PROMPT,
            output_schema=PrudenceOutput,
            generate_content_config=types.GenerateContentConfig(
                temperature=config.temperature,
            )
        )

    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        pr_number = ctx.session.state.get("pr_number")
        repo_name = self.config.repo_name

        if not pr_number:
            yield Event(author=self.name, content="PR number not provided in state.")
            return

        yield Event(author=self.name, content=f"🚀 Starting review for PR #{pr_number} in {repo_name}...")

        # 1. Discovery
        files_metadata = await self.github.get_pr_files_metadata(repo_name, pr_number)
        
        # 2. Triage and Execution Queue
        tasks = []
        for file in files_metadata:
            strategy = TriageEngine.get_strategy(
                file["filename"], 
                file["additions"] + file["deletions"], # Rough line count proxy for triage
                file["patch"]
            )
            
            if strategy == ReviewStrategy.SKIP:
                logger.info(f"Skipping {file['filename']}")
                continue
                
            tasks.append(self.review_file_task(repo_name, pr_number, file, strategy, ctx))

        # 3. Parallel Execution with Immediate Publishing
        if not tasks:
            yield Event(author=self.name, content="No files requiring review found.")
            return

        # We use asyncio.as_completed to yield progress events
        for task in asyncio.as_completed(tasks):
            try:
                result_msg = await task
                yield Event(author=self.name, content=result_msg)
            except Exception as e:
                logger.error(f"Error in review task: {e}")
                yield Event(author=self.name, content=f"❌ Error reviewing a file: {str(e)}")

        yield Event(author=self.name, content="✅ Review completed successfully.")

    async def review_file_task(self, repo_name: str, pr_number: int, file: Dict, strategy: ReviewStrategy, parent_ctx: InvocationContext) -> str:
        async with self.semaphore:
            filename = file["filename"]
            patch = file["patch"]
            sha = file["sha"]

            # Context Preparation
            content = await self.github.get_file_content(repo_name, filename, sha)
            
            if strategy == ReviewStrategy.FULL:
                # Add line numbers
                lines = content.splitlines()
                file_content = "\n".join(f"{i+1:4d} | {line}" for i, line in enumerate(lines))
                changed_lines = parse_patch_lines(patch)
                prompt = FILE_ANALYSIS_PROMPT.format(
                    file_path=filename,
                    file_content=file_content,
                    changed_lines=", ".join(map(str, changed_lines))
                )
            elif strategy in [ReviewStrategy.SURGICAL, ReviewStrategy.PATCH_ONLY]:
                hunks = ContextUtils.extract_hunks(content, patch)
                skeleton = ContextUtils.generate_skeleton(content, filename) if strategy == ReviewStrategy.SURGICAL else "Skipped for Patch Only"
                prompt = HUNK_ANALYSIS_PROMPT.format(
                    file_path=filename,
                    skeleton=skeleton,
                    hunks=hunks
                )
            else:
                return f"Skipped {filename} (Unsupported strategy)"

            # LLM Review
            # We use a sub-invocation to run the reviewer agent
            review_result: PrudenceOutput = await self.reviewer.run_one_shot_async(
                parent_ctx, 
                prompt
            )

            # 4. Immediate Delivery
            if review_result and review_result.comments:
                posted_count = 0
                for comment in review_result.comments:
                    # Final safety check: only comment on modified lines if it's a code file
                    # (Simplified for now, prompt already handles it)
                    try:
                        await self.github.post_comment(
                            repo_name, pr_number, filename, 
                            comment.line, comment.body, comment.suggestion
                        )
                        posted_count += 1
                    except Exception as e:
                        logger.error(f"Failed to post comment on {filename}:{comment.line}: {e}")
                
                return f"📝 Reviewed {filename}: {posted_count} comments posted."
            
            return f"✅ Reviewed {filename}: No issues found."
