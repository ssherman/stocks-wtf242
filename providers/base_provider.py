from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class BaseProvider(ABC):
    """Base class for all API providers"""
    
    @abstractmethod
    def authenticate(self) -> bool:
        """Authenticate with the API provider"""
        pass
    
    @abstractmethod
    def logout(self) -> None:
        """Logout from the API provider"""
        pass
    
    @abstractmethod
    def get_supported_actions(self) -> List[str]:
        """Return list of supported actions for this provider"""
        pass
    
    @abstractmethod
    def execute_action(self, action: str, stocks: List[str] = None, **kwargs) -> Optional[Any]:
        """Execute the specified action for the given stocks or market-wide data"""
        pass
    
    @abstractmethod
    def is_market_wide_action(self, action: str) -> bool:
        """Return True if the action doesn't require stock symbols"""
        pass
    
    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the name/identifier of this provider"""
        pass