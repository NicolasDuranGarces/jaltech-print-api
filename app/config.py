"""
Application configuration loaded from environment variables.
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings."""

    # Printer USB IDs
    printer_vendor_id: str = "0x0416"
    printer_product_id: str = "0x5011"

    # API Server
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # Cash drawer
    auto_open_cash_drawer: bool = True

    # Dos Tintos specific
    store_name: str = "DOS/TINTOS"
    store_slogan: str = "Cafe de espacialidad"
    store_address: str = "Cl. 16 Nte. #14-40, Armenia, Quindio"
    store_nit: str = "123456789"
    logo_path: str = "sources/logo.jpeg"

    # Printer settings
    paper_width: int = 32  # Characters for 58mm paper

    @property
    def vendor_id_int(self) -> int:
        return int(self.printer_vendor_id, 16)

    @property
    def product_id_int(self) -> int:
        return int(self.printer_product_id, 16)

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
