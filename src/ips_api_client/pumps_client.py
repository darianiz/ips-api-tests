from __future__ import annotations

from typing import Any

import requests


class PumpsApiClient:
    """HTTP-клиент для раздела Pumps симулятора инфузионной помпы."""

    def __init__(self, base_url: str, timeout: float = 10.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()

    def get_status(self, pump_id: str) -> requests.Response:
        return self.session.get(
            f"{self.base_url}/api/v1/pumps/{pump_id}/status",
            timeout=self.timeout,
        )

    def get_alerts(self, pump_id: str) -> requests.Response:
        return self.session.get(
            f"{self.base_url}/api/v1/pumps/{pump_id}/alerts",
            timeout=self.timeout,
        )

    def delete_alert(
        self,
        pump_id: str,
        payload: dict[str, Any] | None = None,
    ) -> requests.Response:
        return self.session.delete(
            f"{self.base_url}/api/v1/pumps/{pump_id}/alerts",
            json=payload,
            timeout=self.timeout,
        )

    def delete_all_alerts(self, pump_id: str) -> requests.Response:
        return self.session.delete(
            f"{self.base_url}/api/v1/pumps/{pump_id}/alerts/all",
            timeout=self.timeout,
        )

    def deliver_bolus(self, pump_id: str) -> requests.Response:
        return self.session.post(
            f"{self.base_url}/api/v1/pumps/{pump_id}/bolus/deliver",
            timeout=self.timeout,
        )

    def reset_block(self, pump_id: str) -> requests.Response:
        return self.session.post(
            f"{self.base_url}/api/v1/pumps/{pump_id}/block/reset",
            timeout=self.timeout,
        )

    def close(self) -> None:
        self.session.close()
