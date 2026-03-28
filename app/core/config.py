from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    title: str = "FastAPI Ecommerce API"
    docs_url: str = "/docs"

    # Security settings
    secret_key: str
    access_token_expire_minutes: int = 30
    refresh_token_expire_minutes: int = 60 * 24 * 7  # 7 days
    password_reset_token_expire_minutes: int = 10

    # File upload settings
    upload_directory: str = "uploads"
    max_upload_size: int = 10
    allowed_file_types: set[str] = {".pdf", ".docx", ".txt"}
    allowed_mime_types: set[str] = {"application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "text/plain"}

    # Database settings
    database_url: str

    # Mail settings
    mail_host: str
    mail_port: int
    mail_username: str
    mail_password: str
    mail_from: str
    mail_from_name: str = "SecondBrain"

    # LLM settings
    groq_api_key: str

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()