# This module should load configuration from envarinoment variables
# and export a singleton object to use along the entire program
import os

class Configuration:
    __provider: str
    __model: str
    __repo_name: str
    __temperature: float
    __github_token: str
    __github_app_id: str
    __github_private_key: str
    __github_installation_id: str
    
    def __init__(self):
        self.__provider = os.environ.get("PROVIDER_NAME")
        self.__model = os.environ.get("MODEL_NAME")
        self.__repo_name = os.environ.get("REPO_NAME")
        self.__temperature = os.environ.get("TEMPERATURE", 0.5)
        
        self.__github_token = os.environ.get("GITHUB_TOKEN")
        self.__github_app_id = os.environ.get("GITHUB_APP_ID")
        self.__github_private_key = os.environ.get("GITHUB_PRIVATE_KEY")
        self.__github_installation_id = os.environ.get("GITHUB_INSTALLATION_ID")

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

    @property
    def github_app_id(self):
        return self.__github_app_id

    @property
    def github_private_key(self):
        return self.__github_private_key

    @property
    def github_installation_id(self):
        return self.__github_installation_id
