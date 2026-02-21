"""
Intelix API client for static file analysis.

This module provides a thin client wrapper around the SophosLabs Intelix
Static File Analysis API. It handles:

- Authentication using OAuth2 client credentials
- Submission of files for static analysis
- Polling for analysis completion when processing is asynchronous
- Returning the final analysis report as JSON

All network interactions are performed using a reusable requests.Session.
"""

from __future__ import annotations

import logging
import os
import time
from pathlib import Path
from typing import Any

import requests

from .config import TOKEN_URL, IntelixConfig


class IntelixClient:
    """
    Client for interacting with the SophosLabs Intelix Static Analysis API.

    This class encapsulates authentication, request handling, and polling
    logic required to submit files for static analysis and retrieve reports.
    """

    def __init__(
        self,
        cfg: IntelixConfig,
        session: requests.Session | None = None,
    ) -> None:
        """
        Initialize the Intelix client.

        Args:
            cfg (IntelixConfig): Configuration object containing region,
                timeouts, and polling settings.
            session (requests.Session | None): Optional pre-configured HTTP
                session. If not provided, a new session is created.
        """
        self.cfg = cfg
        self.session = session or requests.Session()
        self._access_token: str | None = None

    def base_url(self) -> str:
        """
        Construct the base URL for the Intelix API based on the configured region.

        Returns:
            str: Base API URL.
        """
        return f"https://{self.cfg.region}.api.labs.sophos.com"

    def login(self) -> str:
        """
        Authenticate with the Intelix API and obtain an access token.

        Authentication uses the OAuth2 client credentials flow. The client ID
        and secret must be provided via the environment variable
        `INTELIX_CREDENTIALS`, encoded as Base64 of `client_id:client_secret`.

        The access token is cached for reuse within the client instance.

        Returns:
            str: Access token.

        Raises:
            RuntimeError: If credentials are missing or authentication fails.
        """
        if self._access_token:
            return self._access_token

        creds_b64 = os.environ.get("INTELIX_CREDENTIALS", "").strip()
        if not creds_b64:
            raise RuntimeError(
                "Missing INTELIX_CREDENTIALS env var. Set it to base64('CLIENT_ID:CLIENT_SECRET')."
            )

        headers = {"Authorization": f"Basic {creds_b64}"}
        data = {"grant_type": "client_credentials"}

        logging.info("Authenticating to Intelix token endpoint...")
        resp = self.session.post(
            TOKEN_URL,
            headers=headers,
            data=data,
            timeout=self.cfg.timeout_seconds,
        )

        if resp.status_code != 200:
            raise RuntimeError(f"Login failed: HTTP {resp.status_code}. Body: {resp.text[:500]}")

        payload = resp.json()
        token = payload.get("access_token")
        if not token:
            raise RuntimeError("Login response did not include access_token.")

        self._access_token = token
        logging.info("Authentication successful.")
        return token

    def auth_headers(self) -> dict[str, str]:
        """
        Build the Authorization header for API requests.

        Returns:
            dict[str, str]: HTTP headers containing the Authorization token.
        """
        token = self.login()
        return {"Authorization": token}

    def submit_static_file(self, file_path: Path) -> dict[str, Any]:
        """
        Submit a file for static analysis and retrieve the analysis report.

        If the analysis completes immediately, the report is returned directly.
        If the API responds with HTTP 202 (Accepted), the method polls the
        corresponding report endpoint until the analysis completes or the
        configured timeout is reached.

        Args:
            file_path (Path): Path to the file to be analyzed.

        Returns:
            dict[str, Any]: Final analysis report as a JSON-compatible dict.

        Raises:
            RuntimeError: If submission or polling encounters an unexpected error.
            TimeoutError: If analysis does not complete within the allowed time.
        """
        url = f"{self.base_url()}/analysis/file/static/v1/"
        logging.info("Submitting for static analysis: %s", file_path)

        with file_path.open("rb") as f:
            files = {"file": f}
            resp = self.session.post(
                url,
                headers=self.auth_headers(),
                files=files,
                timeout=self.cfg.timeout_seconds,
            )

        if resp.status_code == 200:
            logging.info("Report immediately available (HTTP 200): %s", file_path.name)
            return resp.json()

        if resp.status_code == 202:
            body = resp.json()
            job_id = body.get("jobId")
            if not job_id:
                raise RuntimeError(f"HTTP 202 but no jobId in response for {file_path.name}")

            report_url = f"{url}reports/{job_id}"
            logging.info("Job accepted (HTTP 202). Polling report: jobId=%s", job_id)

            deadline = time.time() + self.cfg.max_poll_seconds
            while time.time() < deadline:
                time.sleep(self.cfg.poll_interval_seconds)

                poll_resp = self.session.get(
                    report_url,
                    headers=self.auth_headers(),
                    timeout=self.cfg.timeout_seconds,
                )

                if poll_resp.status_code == 200:
                    logging.info("Report ready (HTTP 200): jobId=%s", job_id)
                    return poll_resp.json()

                if poll_resp.status_code == 202:
                    logging.info("Still processing (HTTP 202): jobId=%s", job_id)
                    continue

                raise RuntimeError(
                    f"Unexpected polling status HTTP {poll_resp.status_code} for jobId={job_id}. "
                    f"Body: {poll_resp.text[:500]}"
                )

            raise TimeoutError(
                f"Timed out waiting for report jobId={job_id} after {self.cfg.max_poll_seconds}s"
            )

        raise RuntimeError(
            f"Unexpected submit status HTTP {resp.status_code} for {file_path.name}. "
            f"Body: {resp.text[:500]}"
        )
