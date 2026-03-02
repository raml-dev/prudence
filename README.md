# Prudence

<div align="center">
    <img src="assets/logo.png" alt="Prudence Logo" width="200"/>
</div>

**Prudence** is an automated, AI-driven code review assistant specifically tailored for the `raml-dev` organization. 

## The Objective

In our daily workflows at `raml-dev`, we found that standard, free code-review tools and general-purpose bots do not provide the level of depth, context, and customization we require. We needed a solution that goes beyond superficial linting and style checks, focusing instead on what truly matters: **architectural integrity, critical bug detection, and performance security**.

Prudence was built to fill this gap. It acts as an intelligent pair of eyes on every Pull Request, analyzing the intent behind the code changes and providing high-value feedback directly where it's needed.

## Key Features

*   **Context-Aware Analysis:** Prudence doesn't just look at isolated chunks of diffs. It reads the entire file to understand the global context (imports, class definitions, variable scopes) while restricting its actual review comments *only* to the lines modified in the current Pull Request.
*   **Severity Filtering (No Pedantry):** We hate noisy bots. Prudence is strictly instructed to ignore minor stylistic issues, whitespace, or naming conventions (levels 1-3). It will only interrupt your workflow if it spots severe issues like potential crashes, security vulnerabilities, or bad architectural choices (levels 4-5).
*   **Deterministic In-Line Commenting:** By calculating precise diff patches and injecting line numbers into the AI's context, Prudence guarantees that its feedback is perfectly anchored to the correct line of code directly in the GitHub PR UI.
*   **GitHub App Integration:** Prudence authenticates as a dedicated GitHub App (`Prudence AI [bot]`), keeping automated reviews cleanly separated from human comments and ensuring robust, token-managed security.
*   **Dry-Run Mode:** Test the waters before making noise. You can run Prudence locally in dry-run mode to see its insights directly in your terminal without publishing anything to the repository.

## Why Prudence?

The goal of Prudence is not to replace human reviewers, but to enhance them. By catching the heavy, structural flaws early and ignoring the trivial ones, Prudence frees up our engineers to focus their manual reviews on business logic and product requirements, drastically speeding up the merge lifecycle within `raml-dev`.

## How to Run

Prudence relies on environment variables for configuration. The easiest way to run the bot is through the provided `Makefile`.

### Prerequisites
1. Ensure you have [uv](https://github.com/astral-sh/uv) installed.
2. Ensure you have your GitHub App credentials (App ID, Private Key, Installation ID) and your chosen LLM Provider API key.

### Configuration
Open the `Makefile` and adjust the variables under the `run` target:
- `PROVIDER_NAME`: e.g., "groq", "openai", "anthropic".
- `GROQ_API_KEY`: Your LLM provider's API key.
- `MODEL_NAME`: The specific model to use (e.g., `moonshotai/kimi-k2-instruct-0905`).
- `REPO_NAME`: Target repository.
- `GITHUB_APP_ID`, `GITHUB_PRIVATE_KEY` (base64 encoded recommended), `GITHUB_INSTALLATION_ID`.

### Execution
To analyze a specific Pull Request and publish comments:
```bash
make run pr_number=123
```

*(Where `123` is the ID of your Pull Request).*

