# This module should load configuration from envarinoment variables
# and export a singleton object to use along the entire program
import os
class Configuration:
    __provider: str
    __model: str
    __repo_name: str
    __temperature: float
    
    def __init__(self):
        self.__provider = os.environ.get("PROVIDER_NAME")
        self.__model = os.environ.get("MODEL_NAME")
        self.__repo_name = os.environ.get("REPO_NAME")
        self.__temperature = os.environ.get("TEMPERATURE", 0.5)

    @property
    def provider(self):
        return self.__provider

    @provider.setter
    def provider(self, value):
        self.__provider = value

    @property
    def model(self):
        return self.__model

    @model.setter
    def model(self, value):
        self.__model = value

    @property
    def repo_name(self):
        return self.__repo_name

    @repo_name.setter
    def repo_name(self, value):
        self.__repo_name = value

    @property
    def temperature(self):
        return self.__temperature

    @temperature.setter
    def temperature(self, value):
        self.__temperature = value
    
    
