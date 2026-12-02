from __future__ import annotations

from subprocess import CompletedProcess

from app.core.booth_config import PrintConfig, StickerpackPrintConfig
from app.services.printing import LPPrintService


WIFI_QUEUE = "HP_OfficeJet_200_Mobile_Series_C94999"
USB_QUEUE = "HP_OfficeJet_200_Mobile_Series_USB"
USB_URI = "usb://HP/OfficeJet%20200%20Mobile%20Series?serial=CN123"


def service() -> LPPrintService:
    return LPPrintService(
        PrintConfig(),
        StickerpackPrintConfig(queue=WIFI_QUEUE, queue_match="HP OfficeJet 200"),
    )


def cups_run(*, usb_connected: bool):
    def run(command, **_kwargs):
        if command == ["lpstat", "-v"]:
            output = (
                f"device for {WIFI_QUEUE}: dnssd://HP%20OfficeJet%20200._ipp._tcp.local/\n"
                f"device for {USB_QUEUE}: {USB_URI}\n"
                "device for DP-QW410: usb://Dai_Nippon_Printing/DP-QW410\n"
            )
        elif command == ["lpinfo", "-v"]:
            output = f"direct {USB_URI}\n" if usb_connected else "network dnssd\n"
        else:
            raise AssertionError(command)
        return CompletedProcess(command, 0, stdout=output, stderr="")

    return run


def test_stickerpack_prefers_connected_usb_queue(monkeypatch) -> None:
    printer = service()
    monkeypatch.setattr("app.services.printing.subprocess.run", cups_run(usb_connected=True))

    assert printer._select_stickerpack_queue(printer.stickerpack_config) == USB_QUEUE


def test_stickerpack_falls_back_to_wifi_when_usb_is_disconnected(monkeypatch) -> None:
    printer = service()
    monkeypatch.setattr("app.services.printing.subprocess.run", cups_run(usb_connected=False))

    assert printer._select_stickerpack_queue(printer.stickerpack_config) == WIFI_QUEUE


def test_stickerpack_falls_back_to_config_when_cups_discovery_fails(monkeypatch) -> None:
    printer = service()
    monkeypatch.setattr(printer, "_cups_output", lambda _command: None)

    assert printer._select_stickerpack_queue(printer.stickerpack_config) == WIFI_QUEUE
