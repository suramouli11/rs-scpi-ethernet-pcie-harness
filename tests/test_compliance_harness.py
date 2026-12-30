from pathlib import Path
import pytest
import yaml
from src.evaluator import evaluate_limit
from src.instrument_driver import ComplianceSession, SimulatedSCPIInstrument

ETH_CFG = yaml.safe_load(Path("configs/ethernet_compliance.yaml").read_text(encoding="utf-8"))
PCIE_CFG = yaml.safe_load(Path("configs/pcie_compliance.yaml").read_text(encoding="utf-8"))


@pytest.mark.parametrize("profile", ETH_CFG["profiles"], ids=lambda p: p["name"])
def test_ethernet_compliance_profile(profile):
    session = ComplianceSession(SimulatedSCPIInstrument())
    assert "Rohde&Schwarz" in session.identify()
    session.select_profile(profile["name"])

    ber = session.measure_float("MEAS:ETH:BER?")
    eyeh = session.measure_float("MEAS:ETH:EYEH?")
    jitter = session.measure_float("MEAS:ETH:JITT?")

    assert evaluate_limit("BER", ber, profile["max_ber"], "max").status in {"PASS", "MARGIN"}
    assert evaluate_limit("EyeHeight_mV", eyeh, profile["min_eye_height_mv"], "min").status == "PASS"
    assert evaluate_limit("Jitter_ps", jitter, profile["max_jitter_ps"], "max").status == "PASS"


@pytest.mark.parametrize("profile", PCIE_CFG["profiles"], ids=lambda p: p["name"])
def test_pcie_compliance_profile(profile):
    session = ComplianceSession(SimulatedSCPIInstrument())
    session.select_profile(profile["name"])

    tj = session.measure_float("MEAS:PCIE:JITT?")
    rloss = session.measure_float("MEAS:PCIE:RLOS?")

    assert evaluate_limit("TotalJitter_ps", tj, profile["max_tj_ps"], "max").status == "PASS"
    assert evaluate_limit("ReturnLoss_dB", rloss, profile["min_return_loss_db"], "min").status == "PASS"


def test_transient_scpi_timeout_recovers_with_retry():
    session = ComplianceSession(SimulatedSCPIInstrument(inject_error_once=True), max_retries=3)
    session.select_profile("100GBASE-KR4")
    val = session.measure_float("MEAS:ETH:EYEH?")
    assert val > 50.0


def test_unknown_profile_raises_scpi_error():
    session = ComplianceSession(SimulatedSCPIInstrument())
    with pytest.raises(RuntimeError, match="Unknown profile"):
        session.select_profile("INVALID_PROFILE")
