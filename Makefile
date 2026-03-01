run:
	@PROVIDER_NAME="groq" \
	GROQ_API_KEY="" \
	MODEL_NAME="moonshotai/kimi-k2-instruct-0905" \
	REPO_NAME="" \
	GITHUB_TOKEN="" \
	GITHUB_APP_ID="" \
	GITHUB_PRIVATE_KEY="" \
	GITHUB_INSTALLATION_ID="" \
	uv run main.py $(pr_number)

.PHONY: run
