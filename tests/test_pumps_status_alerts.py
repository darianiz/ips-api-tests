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
def test_get_pump_status_positive(pumps_client, pump_id: str) -> None:
    with allure.step(f"Запросить статус помпы {pump_id}"):
        response = pumps_client.get_status(pump_id)

    assert response.status_code == 200, (
        f"Ожидался статус 200 для pump_id={pump_id!r}, получен {response.status_code}: {response.text}"
    )

    with allure.step("Проверить схему ответа PumpStatusResponse"):
        payload = PumpStatusResponse.model_validate(response.json())
        assert payload.alerts_count >= 0, (
            f"Поле alerts_count должно быть неотрицательным, получено {payload.alerts_count}"
        )


@allure.epic("IPS API")
@allure.feature("Pumps")
@allure.story("Status and alerts")
@pytest.mark.parametrize("invalid_pump_id", [" ", "bad/id", "pump%00"])
def test_get_pump_status_invalid_id(pumps_client, invalid_pump_id: str) -> None:
    with allure.step(f"Отправить GET /status с невалидным pump_id={invalid_pump_id!r}"):
        response = pumps_client.get_status(invalid_pump_id)

    assert response.status_code in (400, 404, 422), (
        f"Ожидался код ошибки 404 или 422 для pump_id={invalid_pump_id!r}, получен {response.status_code}: {response.text}"
    )
    if response.status_code == 422:
        parsed = ValidationErrorResponse.model_validate(response.json())
        assert len(parsed.detail) > 0, "Список ошибок валидации detail не должен быть пустым"


@allure.epic("IPS API")
@allure.feature("Pumps")
@allure.story("Status and alerts")
def test_get_and_delete_pump_alerts_contract(pumps_client, sample_pump_id: str) -> None:
    with allure.step("Получить текущий список алертов"):
        get_resp = pumps_client.get_alerts(sample_pump_id)
        assert get_resp.status_code == 200, (
            f"Ожидался 200 при GET /alerts, получен {get_resp.status_code}: {get_resp.text}"
        )
        alerts = ALERTS_LIST_ADAPTER.validate_python(get_resp.json())

    alert_payload = (
        alerts[0].model_dump(mode="json")
        if alerts
        else {
            "level": "off",
            "level_str": "",
            "message": "",
            "action_message": "",
            "timestamp": "2026-12-22T21:53:08.844Z",
        }
    )

    with allure.step("Удалить алерт через DELETE /alerts с телом запроса"):
        del_resp = pumps_client.delete_alert(sample_pump_id, payload=alert_payload)
        assert del_resp.status_code == 200, (
            f"Ожидался 200 при DELETE /alerts, получен {del_resp.status_code}: {del_resp.text}"
        )
        remaining = ALERTS_LIST_ADAPTER.validate_python(del_resp.json())
        assert isinstance(remaining, list), "Ответ DELETE /alerts должен быть списком"
