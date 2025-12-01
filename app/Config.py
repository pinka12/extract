from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    OPENAI_API_KEY : str
    OPENAI_MODEL: str
    OPENAI_VOICE_MODEL : str
    SECRET_KEY : str
    ROBOFLOW_KEY:str
    port:int
    MANAGEMENT_SERVICE_URL: str
    model_config = SettingsConfigDict(env_file=".env")


ENV_PROJECT = Settings()
