"""
Configuration definitions for the SophosLabs Intelix Static Analysis client.

This module defines constants and configuration data structures used to
control authentication, request timeouts, and polling behavior when
interacting with the Intelix API.
"""

from __future__ import annotations

from dataclasses import dataclass

TOKEN_URL = "https://api.labs.sophos.com/oauth2/token"


@dataclass(frozen=True)
class IntelixConfig:
    """
    Immutable configuration for the Intelix API client.

    This configuration object groups together runtime parameters that control
    network behavior and polling logic. The dataclass is frozen to ensure
    configuration is not modified at runtime.

    Attributes:
        region (str): Intelix API region subdomain (e.g: "de", "us").
        timeout_seconds (int): HTTP request timeout in seconds.
        poll_interval_seconds (int): Delay in seconds between polling attempts
            when analysis is processed asynchronously.
        max_poll_seconds (int): Maximum total time in seconds to wait for an
            analysis report before timing out.
    """

    region: str = "de"
    timeout_seconds: int = 60
    poll_interval_seconds: int = 5
    max_poll_seconds: int = 20 * 60  # 20 minutes
