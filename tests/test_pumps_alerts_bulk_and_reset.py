from __future__ import annotations

import allure
import pytest
from pydantic import TypeAdapter

from ips_api_client.models import AlertItem, PumpActionResponse, ValidationErrorResponse

ALERTS_LIST_ADAPTER = TypeAdapter(list[AlertItem])


@allure.epic("IPS API")
@allure.feature("Pumps")
@allure.story("Bulk alerts and reset")
def test_delete_all_alerts_positive(pumps_client, sample_pump_id: str) -> None:
    with allure.step("Удалить все алерты через DELETE /alerts/all"):
        response = pumps_client.delete_all_alerts(sample_pump_id)

    assert response.status_code == 200, (
        f"Ожидался 200 при DELETE /alerts/all, получен {response.status_code}: {response.text}"
    )
    items = ALERTS_LIST_ADAPTER.validate_python(response.json())
    assert len(items) == 0, f"После удаления всех алертов ожидался пустой список, получено {len(items)} шт."


@allure.epic("IPS API")
@allure.feature("Pumps")
@allure.story("Bulk alerts and reset")
@pytest.mark.parametrize("action_name", ["bolus_deliver", "block_reset"])
def test_pump_actions_positive(pumps_client, sample_pump_id: str, action_name: str) -> None:
    with allure.step(f"Выполнить действие {action_name} для помпы {sample_pump_id}"):
        if action_name == "bolus_deliver":
            response = pumps_client.deliver_bolus(sample_pump_id)
        else:
            response = pumps_client.reset_block(sample_pump_id)

    assert response.status_code == 200, (
        f"Ожидался 200 для {action_name}, получен {response.status_code}: {response.text}"
    )
    body = PumpActionResponse.model_validate(response.json())
    assert body.status.strip() != "", f"Поле status в ответе {action_name} не должно быть пустым"


@allure.epic("IPS API")
@allure.feature("Pumps")
@allure.story("Bulk alerts and reset")
@pytest.mark.parametrize("invalid_pump_id", [" ", "bad/id"])
def test_reset_block_invalid_pump_id(pumps_client, invalid_pump_id: str) -> None:
    with allure.step(f"Вызвать POST /block/reset с невалидным pump_id={invalid_pump_id!r}"):
        response = pumps_client.reset_block(invalid_pump_id)

    assert response.status_code in (404, 422), (
        f"Ожидался код ошибки 404 или 422 для {invalid_pump_id!r}, получен {response.status_code}: {response.text}"
    )
    if response.status_code == 422:
        ValidationErrorResponse.model_validate(response.json())
