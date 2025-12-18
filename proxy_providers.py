"""
Proxy Provider Integrations
Supports various proxy services for IP rotation by country
"""

import requests
from typing import List, Optional
from bot import ProxyConfig
import logging

logger = logging.getLogger(__name__)


class ProxyProvider:
    """Base class for proxy providers"""
    
    def get_proxies_by_country(self, country: str) -> List[ProxyConfig]:
        """Get proxies for a specific country"""
        raise NotImplementedError


class BrightDataProvider(ProxyProvider):
    """Bright Data (formerly Luminati) proxy provider"""
    
    def __init__(self, username: str, password: str, customer_id: str):
        self.username = username
        self.password = password
        self.customer_id = customer_id
        self.base_url = "https://zproxy.lum-superproxy.io"
    
    def get_proxies_by_country(self, country: str) -> List[ProxyConfig]:
        """Get Bright Data proxies for a country"""
        # Bright Data uses session-based proxies
        # Format: customer-{customer_id}-session-{session_id}:{password}@zproxy.lum-superproxy.io:22225
        proxies = []
        
        # Create multiple session proxies
        for i in range(10):  # Create 10 session proxies
            proxy = ProxyConfig(
                host=f"{self.base_url.replace('https://', '')}",
                port=22225,
                username=f"customer-{self.customer_id}-session-{i}",
                password=self.password,
                country=country
            )
            proxies.append(proxy)
        
        return proxies


class SmartproxyProvider(ProxyProvider):
    """Smartproxy provider integration"""
    
    def __init__(self, username: str, password: str):
        self.username = username
        self.password = password
        self.base_url = "gate.smartproxy.com"
    
    def get_proxies_by_country(self, country: str) -> List[ProxyConfig]:
        """Get Smartproxy proxies for a country"""
        # Smartproxy format: username-country-{country}:password@gate.smartproxy.com:10000
        proxy = ProxyConfig(
            host=self.base_url,
            port=10000,
            username=f"{self.username}-country-{country.lower()}",
            password=self.password,
            country=country
        )
        return [proxy]


class OxylabsProvider(ProxyProvider):
    """Oxylabs proxy provider"""
    
    def __init__(self, username: str, password: str):
        self.username = username
        self.password = password
        self.base_url = "pr.oxylabs.io"
    
    def get_proxies_by_country(self, country: str) -> List[ProxyConfig]:
        """Get Oxylabs proxies for a country"""
        # Oxylabs format: customer-{username}:{password}@pr.oxylabs.io:7777
        # Country specified in session parameter
        proxy = ProxyConfig(
            host=self.base_url,
            port=7777,
            username=f"customer-{self.username}",
            password=self.password,
            country=country
        )
        return [proxy]


class ProxyScrapeProvider(ProxyProvider):
    """ProxyScrape free proxy provider (for testing)"""
    
    def __init__(self):
        self.api_url = "https://api.proxyscrape.com/v2"
    
    def get_proxies_by_country(self, country: str) -> List[ProxyConfig]:
        """Get free proxies from ProxyScrape"""
        try:
            # Note: Free proxies may not support country filtering well
            url = f"{self.api_url}/?request=get&protocol=http&country={country}"
            response = requests.get(url, timeout=10)
            
            proxies = []
            for line in response.text.strip().split('\n'):
                if ':' in line:
                    host, port = line.strip().split(':')
                    proxy = ProxyConfig(
                        host=host,
                        port=int(port),
                        country=country
                    )
                    proxies.append(proxy)
            
            logger.info(f"Fetched {len(proxies)} proxies from ProxyScrape for {country}")
            return proxies
        except Exception as e:
            logger.error(f"Error fetching proxies from ProxyScrape: {str(e)}")
            return []


def get_proxy_provider(provider_name: str, **kwargs) -> Optional[ProxyProvider]:
    """Factory function to get proxy provider instance"""
    providers = {
        "brightdata": BrightDataProvider,
        "smartproxy": SmartproxyProvider,
        "oxylabs": OxylabsProvider,
        "proxyscrape": ProxyScrapeProvider
    }
    
    provider_class = providers.get(provider_name.lower())
    if not provider_class:
        return None
    
    return provider_class(**kwargs)

