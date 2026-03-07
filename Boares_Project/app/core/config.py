from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str
    VERSION: str
    API_V1_STR: str
    DATABASE_URL: str
    UPLOAD_DIR: str

    # Esta linha faz o Pydantic procurar o arquivo .env automaticamente
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)

settings = Settings()