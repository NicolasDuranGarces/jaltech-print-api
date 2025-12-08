"""
Unit tests for configuration module.
"""
import pytest
from unittest.mock import patch
import os


class TestSettings:
    """Tests for Settings configuration."""

    def test_default_settings(self):
        """Test default settings values."""
        with patch.dict(os.environ, {}, clear=True):
            # Clear cache to get fresh settings
            from app.config import Settings
            settings = Settings()

            assert settings.printer_vendor_id == "0x0416"
            assert settings.printer_product_id == "0x5011"
            assert settings.api_host == "0.0.0.0"
            assert settings.api_port == 8000
            assert settings.auto_open_cash_drawer is True

    def test_vendor_id_conversion(self):
        """Test vendor ID hex to int conversion."""
        from app.config import Settings
        settings = Settings(printer_vendor_id="0x1234")
        assert settings.vendor_id_int == 0x1234

    def test_product_id_conversion(self):
        """Test product ID hex to int conversion."""
        from app.config import Settings
        settings = Settings(printer_product_id="0xABCD")
        assert settings.product_id_int == 0xABCD

    def test_settings_from_env(self):
        """Test settings loaded from environment."""
        env_vars = {
            "PRINTER_VENDOR_ID": "0x9999",
            "PRINTER_PRODUCT_ID": "0x8888",
            "API_PORT": "9000",
            "AUTO_OPEN_CASH_DRAWER": "false",
        }
        with patch.dict(os.environ, env_vars):
            from app.config import Settings
            settings = Settings()
            assert settings.printer_vendor_id == "0x9999"
            assert settings.api_port == 9000

    def test_store_settings(self):
        """Test store-specific settings."""
        from app.config import Settings
        settings = Settings()

        assert settings.store_name == "DOS/TINTOS"
        assert "espacialidad" in settings.store_slogan.lower()
        assert settings.paper_width == 32


class TestGetSettings:
    """Tests for get_settings function."""

    def test_get_settings_cached(self):
        """Test that get_settings returns cached instance."""
        from app.config import get_settings

        # Clear cache first
        get_settings.cache_clear()

        settings1 = get_settings()
        settings2 = get_settings()

        assert settings1 is settings2
