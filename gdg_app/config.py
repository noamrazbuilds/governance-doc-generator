from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Governance Document Generator"
    DEBUG: bool = False
    DATABASE_URL: str = "sqlite:///data/governance.db"
    GENERATED_DOCS_DIR: Path = Path("data/generated")
    TEMPLATES_DIR: Path = Path("gdg_app/templates")

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


settings = Settings()
