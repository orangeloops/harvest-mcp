"""Basic planned-vs-tracked coverage."""

import pytest

from forecast.modules.users.services.models import ForecastUser
from harvest.modules.time_totals.services import time_summary_service
from harvest.modules.users.services.models import HarvestUser


@pytest.mark.unit
async def test_basic_planned_vs_tracked_compares_forecast_and_harvest(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Planned hours come from Forecast assignments; tracked hours from Harvest."""

    async def fake_fetch_my_user() -> HarvestUser:
        """Stub authenticated Harvest user for ``build_time_summary``."""
        return HarvestUser(
            id=10,
            first_name="Ada",
            last_name="Lovelace",
            email="ada@example.com",
        )

    async def fake_forecast_users(is_active: bool = True) -> list[ForecastUser]:
        """Stub Forecast directory linking Harvest user 10 to Forecast id 20."""
        assert is_active is True
        return [ForecastUser(id=20, harvest_user_id=10)]

    async def fake_fetch_assignments(
        start_date: str,
        end_date: str,
        source: str,
        source_id: int,
    ) -> list[dict[str, object]]:
        """Stub Forecast assignments (``allocation`` in seconds)."""
        assert (start_date, end_date, source, source_id) == (
            "2026-01-05",
            "2026-01-06",
            "user",
            20,
        )
        return [
            {
                "start_date": "2026-01-05",
                "end_date": "2026-01-06",
                "allocation": 7200,
                "project_id": 100,
            }
        ]

    async def fake_fetch_time_entries_response(
        params: dict[str, str],
        *,
        fetch_all: bool,
    ) -> dict[str, list[dict[str, float]]]:
        """Stub Harvest time entries used to compute tracked hours."""
        assert params == {
            "from": "2026-01-05",
            "to": "2026-01-06",
            "user_id": "10",
        }
        assert fetch_all is True
        return {"time_entries": [{"hours": 2.5}, {"hours": 3.0}]}

    monkeypatch.setattr(time_summary_service, "fetch_my_user", fake_fetch_my_user)
    monkeypatch.setattr(
        time_summary_service,
        "forecast_fetch_users",
        fake_forecast_users,
    )
    monkeypatch.setattr(
        time_summary_service,
        "fetch_assignments",
        fake_fetch_assignments,
    )
    monkeypatch.setattr(
        time_summary_service,
        "fetch_time_entries_response",
        fake_fetch_time_entries_response,
    )

    result = await time_summary_service.build_time_summary(
        "2026-01-05",
        "2026-01-06",
    )

    assert result["planned_hours"] == 4.0
    assert result["tracked_hours"] == 5.5
    assert result["delta_hours"] == 1.5
    assert result["assignment_count"] == 1
