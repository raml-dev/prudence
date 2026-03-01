from typing import List
from github import Github
from langchain_core.prompts import ChatPromptTemplate
from configuration.config import Configuration
from pydantic import BaseModel
from agent.prompts import SYSTEM_PROMPT, FILE_ANALYSIS_PROMPT

class Comment(BaseModel):
    line: int
    body: str

class PrudenceOutput(BaseModel):
    file: str
    comments: List[Comment]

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
        g = Github(self.__config.github_token)
        repo = g.get_repo(self.__config.repo_name)
        pr = repo.get_pull(pr_number)
        files = pr.get_files()
        
        results = []
        for file in files:
            file_content = repo.get_contents(file.filename, ref=pr.head.sha).decoded_content.decode("utf-8")
            prompt = FILE_ANALYSIS_PROMPT.format(file_path=file.filename, file_content=file_content)
            review = self.run(prompt)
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
