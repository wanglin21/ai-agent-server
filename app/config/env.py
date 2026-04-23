from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Optional


class EnvSettings(BaseSettings):
  llm_key_local: str = Field(..., env="LLM_KEY_LOCAL")
  llm_key_huoshan: str = Field(..., env="LLM_KEY_HUOSHAN")
  llm_key_bailian: str = Field(..., env="LLM_KEY_BAILIAN")
  llm_key_deepseek: str = Field(..., env="LLM_KEY_DEEPSEEK")

  server_port: int = Field(..., env="SERVER_PORT")
  server_enable_cors: bool = Field(..., env="SEVER_ENABLE_CORS")


  class Config:
    env_file = ".env"
    env_file_encoding = "utf-8"
    extra="ignore"  # 忽略 .env 中未定义的字段


env = EnvSettings()
