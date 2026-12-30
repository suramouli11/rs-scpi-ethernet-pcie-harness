# Automated SCPI Compliance Harness — IEEE 802.3 Ethernet (25G/100G/400G) & PCIe

Modular Python hardware-in-the-loop (HIL) validation harness using SCPI / RsInstrument-style drivers, YAML-driven compliance test plans, parameterized Pytest suites, retry state machines, and structured artifact reporting.

> **Note:** Physical oscilloscope / BERT hardware is abstracted behind `SCPITransport` with a deterministic `SimulatedSCPIInstrument` backend so all compliance checks run cleanly on standard CI runners without lab equipment.

## Key Engineering Highlights
- **SCPI Transport Abstraction:** Clean driver protocol supporting `*IDN?`, `SYST:ERR?`, `MEAS:ETH:BER?`, `MEAS:ETH:EYEH?`, `MEAS:PCIE:JITT?`, and `MEAS:PCIE:RLOS?` with automatic error-queue draining and retry backoff.
- **YAML-Driven Compliance Test Plans:** Declarative limits for **IEEE 802.3 25G/100G/400G Ethernet** (`configs/ethernet_compliance.yaml`) and **PCIe Gen4/Gen5** (`configs/pcie_compliance.yaml`).
- **Margin / Pass / Fail Classification:** Reports exact guard-band margins (not just boolean pass/fail) for engineering triage.
- **Automated Reporting:** Generates JSON telemetry + JUnit XML for sprint review and CI quality gates.

## Quick Start
```bash
pip install -r requirements.txt
pytest -v --junitxml=reports/junit.xml
```

## Built By
**Suramouli Naga Sandeep** — SDET & Embedded Validation Engineer
LinkedIn: https://linkedin.com/in/suramouli-sandeep | GitHub: https://github.com/suramouli11
