from __future__ import annotations

import allure
import pytest
from pydantic import TypeAdapter

from ips_api_client.models import AlertItem, PumpStatusResponse, ValidationErrorResponse

ALERTS_LIST_ADAPTER = TypeAdapter(list[AlertItem])


@allure.epic("IPS API")
@allure.feature("Pumps")
@allure.story("Status and alerts")
@pytest.mark.parametrize("pump_id", ["pump-1", "pump_01", "123"])
def test_get_pump_status_positive(pumps_client, pump_id):
    response = pumps_client.get_status(pump_id)
    assert response.status_code == 200
    payload = PumpStatusResponse.model_validate(response.json())
    assert payload.alerts_count >= 0


@allure.epic("IPS API")
@allure.feature("Pumps")
@allure.story("Status and alerts")
@pytest.mark.parametrize("invalid_pump_id", ["bad/id", "pump%00"])
def test_get_pump_status_invalid_id(pumps_client, invalid_pump_id):
    response = pumps_client.get_status(invalid_pump_id)

    assert response.status_code in (400, 404, 422)

    if response.status_code == 422:
        parsed = ValidationErrorResponse.model_validate(response.json())
        assert len(parsed.detail) > 0


@allure.epic("IPS API")
@allure.feature("Pumps")
@allure.story("Status and alerts")
def test_get_and_delete_pump_alerts_contract(pumps_client, sample_pump_id):
    get_resp = pumps_client.get_alerts(sample_pump_id)

    assert get_resp.status_code == 200

    alerts = ALERTS_LIST_ADAPTER.validate_python(get_resp.json())

    if not alerts:
        pytest.skip("На помпе нет алертов для проверки DELETE")

    alert_payload = alerts[0].model_dump(mode="json")

    del_resp = pumps_client.delete_alert(
        sample_pump_id,
        payload=alert_payload,
    )

    assert del_resp.status_code == 200

    remaining = ALERTS_LIST_ADAPTER.validate_python(del_resp.json())
    assert isinstance(remaining, list)
