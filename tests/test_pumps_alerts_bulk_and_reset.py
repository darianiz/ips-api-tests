from __future__ import annotations

import allure
import pytest
from pydantic import TypeAdapter

from ips_api_client.models import AlertItem, PumpActionResponse, ValidationErrorResponse

ALERTS_LIST_ADAPTER = TypeAdapter(list[AlertItem])


@allure.epic("IPS API")
@allure.feature("Pumps")
@allure.story("Alerts")
def test_delete_all_alerts_positive(pumps_client, sample_pump_id):
    response = pumps_client.delete_all_alerts(sample_pump_id)

    assert response.status_code == 200

    items = ALERTS_LIST_ADAPTER.validate_python(response.json())
    assert len(items) == 0


@allure.epic("IPS API")
@allure.feature("Pumps")
@allure.story("Pump actions")
@pytest.mark.parametrize("action_name", ["bolus_deliver", "block_reset"])
def test_pump_actions_positive(pumps_client, sample_pump_id, action_name):
    if action_name == "bolus_deliver":
        response = pumps_client.deliver_bolus(sample_pump_id)
    else:
        response = pumps_client.reset_block(sample_pump_id)

    assert response.status_code == 200

    body = PumpActionResponse.model_validate(response.json())
    assert body.status.strip() != ""


@allure.epic("IPS API")
@allure.feature("Pumps")
@allure.story("Pump actions")
@pytest.mark.parametrize("invalid_pump_id", ["bad/id"])
def test_reset_block_invalid_pump_id(pumps_client, invalid_pump_id):
    response = pumps_client.reset_block(invalid_pump_id)

    assert response.status_code in (404, 422)

    if response.status_code == 422:
        ValidationErrorResponse.model_validate(response.json())
