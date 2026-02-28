from linden.core import AgentConfiguration, AgentRunner
from linden.provider import Provider
from configuration.config import Configuration
from pydantic import BaseModel
from agent.prompts import SYSTEM_PROMPT

class PrudenceOutput(BaseModel):
    id: str
    file: str
    # TODO: define the entire model

class Prudence:
    __reviewer: AgentRunner
    
    def __init__(self, config: Configuration): 
        config = AgentConfiguration(
            user_id=config.repo_name, 
            name="reviewer",
            model=config.model, 
            temperature=config.temperature,
            system_prompt=SYSTEM_PROMPT,
            output_type=PrudenceOutput,
            client=self._get_provider(config.provider),
            retries=3)
        self.__reviewer = AgentRunner(config=config)
    
    def run(self, prompt: str) -> PrudenceOutput:
        return self.__reviewer.run(user_question=prompt, stream=False)
    
    def _get_provider(self, provider: str) -> Provider:
        
        match provider.lower():
            case "openai":
                return Provider.OPENAI
            case "groq":
                return Provider.GROQ
            case "anthropic":
                return Provider.ANTHROPIC
            case "google":
                return Provider.GOOGLE
            case "ollama":
                return Provider.OLLAMA

        return "not-supported" 
