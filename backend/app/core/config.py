"""Safe defaults: boot and test without secrets, network or a downloaded model."""

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"
EMBEDDING_DIMENSIONS = 384
MAX_INPUT_CHARACTERS = 1500
MAX_ATOMIC_CLAIMS = 5
MAX_REFERENCE_HOPS = 2
MAX_REFORMULATIONS = 1


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file="../.env", extra="ignore", frozen=True)

    database_url: SecretStr = SecretStr(
        "postgresql+psycopg://claimveritas:local-demo-only@127.0.0.1:5432/claimveritas"
    )
    live_llm_enabled: bool = False
    local_review_enabled: bool = False
    llm_provider: str = "openai"
    llm_model: str = "gpt-6.1-sol"
    llm_api_key: SecretStr = SecretStr("")
    llm_max_calls: int = Field(default=0, ge=0)
    llm_max_total_tokens: int = Field(default=0, ge=0)
    llm_max_tokens_per_call: int = Field(default=4096, ge=1, le=32768)
