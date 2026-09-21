from datetime import date

from backend.app.readiness import audit_readiness


def test_readiness_does_not_claim_current_inference_without_all_dynamic_channels():
    result = audit_readiness("D:/OceanEmbedd", date(2026, 9, 20))

    assert result["can_run_full_model"] is False
    assert result["status"] == "blocked"
    assert "sss" in result["blockers"]
    assert "uo" in result["blockers"]
    assert "u10" in result["blockers"]
    assert result["channels"]["bathy"]["status"] == "static"


def test_readiness_contract_has_all_fourteen_channels():
    result = audit_readiness("D:/OceanEmbedd", date(2026, 9, 20))

    assert len(result["contract"]) == 14
    assert set(result["contract"]) == {
        "sst", "sss", "sla", "adt", "uo", "vo", "ugos", "vgos",
        "u10", "v10", "bathy", "land", "sin_doy", "cos_doy",
    }
