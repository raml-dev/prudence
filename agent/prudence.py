from linden.core import AgentConfiguration, AgentRunner
from linden.provider import Provider
from pydantic import BaseModel

class PrudenceOutput(BaseModel):
    id: str
    file: str
    # TODO: define the model

class Prudence:
    reviewer: AgentRunner
    
    def __init__(self, provider: str): 
        # TODO: choose provider
        config = AgentConfiguration(
            # user_id="", TODO: repo name
            name="reviewer",
            # model="gpt-4", TODO: configured as env
            temperature=0.7,
            system_prompt="", # TODO: should be loaded from external file or module
            output_type=PrudenceOutput,
            client=Provider.OPENAI,  # AI provider enum to switch in config
            retries=3)
        self.reviewer = AgentRunner(config=config)
    
    def run(self, prompt: str) -> PrudenceOutput:
        return self.reviewer.run(user_question=prompt, stream=False)
