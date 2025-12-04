"""
Services layer for business logic.
This layer sits between Views and Controllers/Models.
"""

from .sales_service import SalesService

__all__ = ['SalesService']
