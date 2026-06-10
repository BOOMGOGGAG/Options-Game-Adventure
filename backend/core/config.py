from typing import List
from pydantic_settings import BaseSettings
from pydantic import field_validator

class Settings(BaseSettings):
  API_PREFIX: str = "/api"
  DEBUG: bool = False

  DATABASE_URL: str

  ALLOWED_ORIGINS: str = ""

  OPENAI_API_KEY: str = "lm-studio"
  OPENAI_BASE_URL: str = "http://127.0.0.1:1234/v1"
  OPENAI_MODEL: str = "meta-llama-3.1-8b-instruct"

  @field_validator("ALLOWED_ORIGINS")
  def parse_allowed_origins(cls, v: str) -> List[str]:
    return v.split(",") if v else []

  class Config:
    env_file = ".env"
    env_file_encoding = "utf-8"
    case_sensitive = True

settings = Settings()