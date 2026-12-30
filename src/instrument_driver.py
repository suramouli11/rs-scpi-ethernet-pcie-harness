import time
from typing import Dict, List, Protocol


class SCPITransport(Protocol):
    def query(self, command: str) -> str: ...
    def write(self, command: str) -> None: ...


class SimulatedSCPIInstrument:
    """Deterministic mock SCPI instrument modeling high-speed Ethernet/PCIe measurements."""

    def __init__(self, model: str = "RTP164-SIM", inject_error_once: bool = False) -> None:
        self.model = model
        self._error_queue: List[str] = ['0,"No error"']
        self._inject_error_once = inject_error_once
        self._active_profile: str = "100GBASE-KR4"
        self._measurements: Dict[str, Dict[str, float]] = {
            "25GBASE-CR": {"ber": 1.2e-13, "eyeh_mv": 72.4, "jitter_ps": 2.9},
            "100GBASE-KR4": {"ber": 3.5e-13, "eyeh_mv": 61.8, "jitter_ps": 2.7},
            "400GBASE-DR4": {"ber": 1.1e-5, "eyeh_mv": 44.5, "jitter_ps": 2.3},
            "PCIe_Gen4_x16": {"tj_ps": 10.8, "rloss_db": 14.2},
            "PCIe_Gen5_x16": {"tj_ps": 7.2, "rloss_db": 15.6},
        }

    def write(self, command: str) -> None:
        cmd = command.strip()
        if cmd.startswith("CONF:PROF "):
            prof = cmd.split(" ", 1)[1].strip()
            if prof not in self._measurements:
                self._error_queue.insert(0, f'-222,"Unknown profile: {prof}"')
            else:
                self._active_profile = prof

    def query(self, command: str) -> str:
        cmd = command.strip().upper()
        if self._inject_error_once and cmd.startswith("MEAS:"):
            self._inject_error_once = False
            raise TimeoutError("Transient VISA/SCPI query timeout")
        if cmd == "*IDN?":
            return f"Rohde&Schwarz,{self.model},SIM0001,FW-5.40"
        if cmd == "SYST:ERR?":
            return self._error_queue.pop(0) if len(self._error_queue) > 1 else self._error_queue[0]
        m = self._measurements[self._active_profile]
        mapping = {
            "MEAS:ETH:BER?": m.get("ber"),
            "MEAS:ETH:EYEH?": m.get("eyeh_mv"),
            "MEAS:ETH:JITT?": m.get("jitter_ps"),
            "MEAS:PCIE:JITT?": m.get("tj_ps"),
            "MEAS:PCIE:RLOS?": m.get("rloss_db"),
        }
        if cmd in mapping and mapping[cmd] is not None:
            return f"{mapping[cmd]:.6e}"
        self._error_queue.insert(0, f'-113,"Undefined header: {cmd}"')
        return "NAN"


class ComplianceSession:
    """High-level compliance session with retry logic and SCPI error-queue verification."""

    def __init__(self, transport: SCPITransport, max_retries: int = 3) -> None:
        self.transport = transport
        self.max_retries = max_retries

    def identify(self) -> str:
        return self._query_with_retry("*IDN?")

    def select_profile(self, profile_name: str) -> None:
        self.transport.write(f"CONF:PROF {profile_name}")
        err = self._query_with_retry("SYST:ERR?")
        if not err.startswith("0,"):
            raise RuntimeError(f"SCPI configuration error: {err}")

    def measure_float(self, scpi_cmd: str) -> float:
        raw = self._query_with_retry(scpi_cmd)
        if raw.upper() == "NAN":
            raise ValueError(f"Instrument returned NAN for {scpi_cmd}")
        return float(raw)

    def _query_with_retry(self, cmd: str) -> str:
        last_exc = None
        for attempt in range(1, self.max_retries + 1):
            try:
                return self.transport.query(cmd)
            except TimeoutError as exc:
                last_exc = exc
                time.sleep(0.05 * attempt)
        raise last_exc or RuntimeError(f"Failed SCPI query: {cmd}")
