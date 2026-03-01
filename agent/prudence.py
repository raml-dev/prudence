from typing import List
from integration.github import GitHubProvider
from langchain_core.prompts import ChatPromptTemplate
from configuration.config import Configuration
from agent.prompts import SYSTEM_PROMPT, FILE_ANALYSIS_PROMPT
from agent.models import PrudenceOutput, Comment

class Prudence:
    def __init__(self, config: Configuration): 
        self.__config = config
        llm = self._get_provider()
        prompt_template = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            ("user", "{prompt}")
        ])
        try:
            llm_with_structured_output = llm.with_structured_output(PrudenceOutput, method="json_mode")
        except NotImplementedError:
            # Fallback for models that might not support json_mode
            llm_with_structured_output = llm.with_structured_output(PrudenceOutput)
        self.__chain = prompt_template | llm_with_structured_output

    def analyze_pr(self, pr_number: int) -> List[PrudenceOutput]:
        files_data = GitHubProvider.get_pr_files(self.__config.repo_name, pr_number)
        
        results = []
        for file_data in files_data:
            changed_lines = file_data.get("changed_lines", [])
            
            # Skip file if no lines were added/modified (e.g. only deletions)
            if not changed_lines:
                continue

            changed_lines_str = ", ".join(map(str, changed_lines))
            prompt = FILE_ANALYSIS_PROMPT.format(
                file_path=file_data["filename"], 
                file_content=file_data["content"],
                changed_lines=changed_lines_str
            )
            
            review = self.run(prompt)
            
            # Programmatically filter out any comments that the AI hallucinated outside the allowed diff or are too low severity
            valid_comments = []
            if review and review.comments:
                for comment in review.comments:
                    if comment.line not in changed_lines:
                        print(f"Skipping AI comment on {file_data['filename']} line {comment.line} (not in PR diff)")
                    elif getattr(comment, 'severity', 5) < 4:
                        print(f"Skipping AI comment on {file_data['filename']} line {comment.line} (severity {comment.severity} too low)")
                    else:
                        valid_comments.append(comment)
                        
                review.comments = valid_comments
                
            if review and review.comments:
                results.append(review)
            
        return results
    
    def run(self, prompt: str) -> PrudenceOutput:
        return self.__chain.invoke({"prompt": prompt})
    
    def _get_provider(self):
        if not self.__config.provider:
            raise ValueError("The 'PROVIDER_NAME' environment variable is not set. Please set it to a valid provider (e.g., 'openai', 'groq').")
        
        provider_name = self.__config.provider.lower()
        if provider_name == "openai":
            from langchain_openai import ChatOpenAI
            return ChatOpenAI(model=self.__config.model, temperature=self.__config.temperature, max_retries=3)
        elif provider_name == "groq":
            from langchain_groq import ChatGroq
            return ChatGroq(model=self.__config.model, temperature=self.__config.temperature, max_retries=3)
        elif provider_name == "anthropic":
            from langchain_anthropic import ChatAnthropic
            return ChatAnthropic(model=self.__config.model, temperature=self.__config.temperature, max_retries=3)
        elif provider_name == "google":
            from langchain_google_genai import ChatGoogleGenerativeAI
            return ChatGoogleGenerativeAI(model=self.__config.model, temperature=self.__config.temperature, max_retries=3)
        elif provider_name == "ollama":
            from langchain_community.chat_models import ChatOllama
            return ChatOllama(model=self.__config.model, temperature=self.__config.temperature)
        
        raise ValueError(f"Provider '{provider_name}' is not supported.")
