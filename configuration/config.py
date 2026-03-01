# This module should load configuration from envarinoment variables
# and export a singleton object to use along the entire program
import os
class Configuration:
    __provider: str
    __model: str
    __repo_name: str
    __temperature: float
    __github_token: str
    
    def __init__(self):
        self.__provider = os.environ.get("PROVIDER_NAME")
        self.__model = os.environ.get("MODEL_NAME")
        self.__repo_name = os.environ.get("REPO_NAME")
        self.__temperature = os.environ.get("TEMPERATURE", 0.5)
        self.__github_token = os.environ.get("GITHUB_TOKEN")

    @property
    def provider(self):
        return self.__provider

    @property
    def model(self):
        return self.__model

    @property
    def repo_name(self):
        return self.__repo_name

    @property
    def temperature(self):
        return self.__temperature
        
    @property
    def github_token(self):
        return self.__github_token

    
    
