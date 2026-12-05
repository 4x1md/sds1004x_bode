"""Bode bridge adapter for the Hantek HDG3000B function generators."""

from __future__ import annotations

import re

from pyvisa import ResourceManager

from . import constants
from .base_awg import BaseAWG
from .exceptions import NotSupportedError
from .hantek import HDG3000B, FunctionType, discover


class Hdg3000bDriver(BaseAWG):
    SHORT_NAME = "hdg3000b"
    DEFAULT_PORT = "auto"

    def __init__(
        self,
        port: str = DEFAULT_PORT,
        baud_rate: int = 0,
        timeout: int = 5,
        log_debug: bool = False,
        force_pyvisa_py: bool = False,
    ):
        super().__init__(log_debug=log_debug, force_pyvisa_py=force_pyvisa_py)
        self.uri = port
        self.timeout_ms = timeout * 1000
        self.rm: ResourceManager | None = None
        self.device: HDG3000B | None = None

    def initialize(self):
        if self.device is not None:
            return
        self.rm = ResourceManager("@py" if self.force_pyvisa_py else "")
        try:
            uri = self.uri
            if uri == self.DEFAULT_PORT:
                addresses = discover(self.rm)
                if len(addresses) != 1:
                    raise RuntimeError(
                        f"Found {len(addresses)} Hantek USB candidates. "
                        "Connect one generator or specify a VISA address."
                    )
                (uri,) = addresses
            self.printdebug(f"Connecting to {uri!r}")
            self.device = HDG3000B(self.rm, uri, timeout_ms=self.timeout_ms)
            identity = self.get_id()
            if not re.match(r"Hantek,\s*HDG30\d{2}B(?:\s*,|$)", identity, re.I):
                raise RuntimeError(
                    f"Expected a Hantek HDG3000B series AWG, got {identity!r}"
                )
        except BaseException:
            self.disconnect()
            raise

    def disconnect(self):
        device, self.device = self.device, None
        rm, self.rm = self.rm, None
        try:
            if device is not None:
                device.disconnect()
        finally:
            if rm is not None:
                rm.close()

    def _connected_device(self) -> HDG3000B:
        if self.device is None:
            raise RuntimeError("Hantek AWG is not initialized")
        return self.device

    def get_id(self) -> str:
        return self._connected_device().getId()

    def enable_output(self, channel: int, on: bool):
        device = self._connected_device()
        for ch in (1, 2) if channel == 0 else (channel,):
            device.enableOutput(ch, on)

    def set_frequency(self, channel: int, freq: float):
        self._connected_device().setFrequency(channel, freq)

    def set_phase(self, channel: int, phase: float):
        self._connected_device().setPhase(channel, phase)

    def set_wave_type(self, channel: int, wave_type: int):
        device = self._connected_device()
        waveforms = {
            constants.SINE: (FunctionType.SINusoid, None),
            constants.TRIANGLE: (FunctionType.RAMP, device.setRampSymetry),
            constants.SQUARE: (FunctionType.SQUare, device.setSquereDutyPeriod),
            constants.PULSE: (FunctionType.PULSe, device.setPulseDutyPeriod),
        }
        if wave_type not in waveforms:
            raise NotSupportedError(f"Unsupported Hantek waveform: {wave_type}")
        function, set_shape = waveforms[wave_type]
        device.setFunctionType(channel, function)
        if set_shape is not None:
            set_shape(channel, 50.0)

    def set_amplitude(self, channel: int, amplitude: float):
        self._connected_device().setAmplitude(channel, amplitude)

    def set_offset(self, channel: int, offset: float):
        self._connected_device().setOffset(channel, offset)

    def set_load_impedance(self, channel: int, z: float):
        self._connected_device().setLoadImpedance(channel, z)
