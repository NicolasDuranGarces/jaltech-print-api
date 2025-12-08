"""
Unit tests for dependencies module.
"""
from unittest.mock import Mock, patch

from app.api.deps import get_printer_service, reset_printer_service


class TestPrinterServiceDependency:
    """Tests for printer service dependency management."""

    def test_get_printer_service_singleton(self):
        """Test that get_printer_service returns same instance."""
        service1 = get_printer_service()
        service2 = get_printer_service()
        
        # Should be the same instance (singleton pattern)
        assert service1 is service2

    def test_reset_printer_service_creates_new(self):
        """Test that reset_printer_service creates new instance."""
        old_service = get_printer_service()
        
        new_service = reset_printer_service(vendor_id=0x1234, product_id=0x5678)
        
        # Should be a different instance
        assert new_service is not old_service
        assert new_service.vendor_id == 0x1234
        assert new_service.product_id == 0x5678

    def test_reset_printer_service_updates_global(self):
        """Test that reset updates the global service instance."""
        reset_printer_service(vendor_id=0xAAAA, product_id=0xBBBB)
        
        current_service = get_printer_service()
        
        assert current_service.vendor_id == 0xAAAA
        assert current_service.product_id == 0xBBBB
