from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "NexusISP API - MVP"
    VERSION: str = "1.0.0"
    
    # URL do banco de dados (deve usar postgresql+asyncpg)
    DATABASE_URL: str

    # Configurações do WhatsApp (deixando pronto para o próximo passo)
    WHATSAPP_VERIFY_TOKEN: str = "nexus_dev_token"
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()