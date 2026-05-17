import os
import google.auth
from google.adk.apps import App
from configuration.config import Configuration
from integration.github import GitHubProvider
from agent.engine import PrudenceEngine

# 1. Load Configuration
config = Configuration()

# 2. Initialize GitHub Provider
github_provider = GitHubProvider(
    token=config.github_token,
    app_id=config.github_app_id,
    private_key=config.github_private_key,
    installation_id=config.github_installation_id
)

# 3. Define the Root Agent
root_agent = PrudenceEngine(
    name="prudence",
    config=config,
    github_provider=github_provider
)

# 4. Create the ADK App
app = App(
    root_agent=root_agent,
    name="agent", # Must match the directory name
)
