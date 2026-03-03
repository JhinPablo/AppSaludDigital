from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "ProyectoSalud FHIR-lite API"
    environment: str = "dev"
    database_url: str = Field(..., alias="DATABASE_URL")

    access_keys: str = Field(..., alias="ACCESS_KEYS")
    encryption_key: str = Field(..., alias="ENCRYPTION_KEY")

    admin_permission_key: str = Field("admin-please-change", alias="ADMIN_PERMISSION_KEY")
    medico_permission_key: str = Field("medico-please-change", alias="MEDICO_PERMISSION_KEY")
    paciente_permission_key: str = Field("paciente-please-change", alias="PACIENTE_PERMISSION_KEY")

    rate_limit_per_minute: int = Field(120, alias="RATE_LIMIT_PER_MINUTE")
    cors_origins: str = Field("*", alias="CORS_ORIGINS")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def access_key_set(self) -> set[str]:
        return {item.strip() for item in self.access_keys.split(",") if item.strip()}

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


settings = Settings()
