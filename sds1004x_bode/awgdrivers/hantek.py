"""VISA and SCPI API for the Hantek HDG3000B, from the scpi project."""

from __future__ import annotations

from abc import ABC, abstractmethod
from enum import Enum, IntEnum, auto
from math import inf
from typing import cast

from pyvisa import ResourceManager
from pyvisa.resources import MessageBasedResource
from pyvisa.rname import USBInstr

USB_IDS = (0x0483, 0x5740)
TIMEOUT_MS = 2000


class BuiltinArbitratyWaveForm(str, Enum):
    def _generate_next_value_(name, start, count, last_values):
        return name.lower()

    __str__ = str.__str__

    ACOS = auto()
    ACOSH = auto()
    ACOTCON = auto()
    ACOTHCON = auto()
    ACOTHPRO = auto()
    ACOTPRO = auto()
    ACSCCON = auto()
    ACSCHCON = auto()
    ACSCHPRO = auto()
    ACSCPRO = auto()
    ASECCON = auto()
    ASECH = auto()
    ASECPRO = auto()
    ASIN = auto()
    ASINH = auto()
    ATAN = auto()
    ATANH = auto()
    CARDIAC = auto()
    EEG = auto()
    EMG = auto()
    EOG = auto()
    PULSEILOGRAM = auto()
    RESSPEED = auto()
    ABSSINE = auto()
    ABSSINEHALF = auto()
    AMPALT = auto()
    ATTALT = auto()
    GAUSSPULSE = auto()
    NPULSE = auto()
    NEGRAMP = auto()
    PPULSE = auto()
    SINETRA = auto()
    SINEVER = auto()
    STAIRDN = auto()
    STAIRUD = auto()
    STAIRUP = auto()
    TRAPEZIA = auto()
    ARB_2 = auto()
    AIRY = auto()
    BESSELJ = auto()
    BESSELY = auto()
    CAUCHY = auto()
    CUBIC = auto()
    DIRICHLET = auto()
    ERF = auto()
    ERFINV = auto()
    ERFC = auto()
    ERFCINV = auto()
    EXPFALL = auto()
    EXPRISE = auto()
    GAUSS = auto()
    HANERSINE = auto()
    HAVERSINE = auto()
    LAPLACE = auto()
    LEGEND = auto()
    LOG = auto()
    LOGNORMAL = auto()
    LORENTZ = auto()
    MAXWELL = auto()
    RAYLEIGH = auto()
    VERSIERA = auto()
    WEIBULL = auto()
    LFPLUSE = auto()
    TENS1 = auto()
    TENS2 = auto()
    TENS3 = auto()
    AM = auto()
    FM = auto()
    PFM = auto()
    PM = auto()
    PWM = auto()
    BANDLIMITED = auto()
    BLASEIWAVE = auto()
    BUTTERWORTH = auto()
    CWPULSE = auto()
    CHEBYSHEV1 = auto()
    CHEBYSHEV2 = auto()
    COMBIN = auto()
    CPULSE = auto()
    DAMP = auto()


def openRM() -> ResourceManager:
    return ResourceManager("@py")


def discover(rm: ResourceManager) -> tuple[str, ...]:
    """Return candidate USBTMC addresses exactly as reported by VISA."""
    addresses = []
    for uri in rm.list_resources("USB?*::INSTR"):
        address = USBInstr.from_string(uri)
        ids = tuple(
            int(value, 16 if value.lower().startswith("0x") else 10)
            for value in (address.manufacturer_id, address.model_code)
        )
        if ids == USB_IDS:
            addresses.append(uri)
    return tuple(addresses)


class SCPIDevice(ABC):
    def __init__(
        self,
        rm: ResourceManager,
        uri: str,
        connect: bool = True,
        *,
        timeout_ms: int = TIMEOUT_MS,
    ) -> None:
        self.rm = rm
        self.uri = uri
        self.timeout_ms = timeout_ms
        self.client: MessageBasedResource | None = None
        if connect:
            self.connect()

    def _connected_client(self) -> MessageBasedResource:
        if self.client is None:
            raise RuntimeError("SCPI device is not connected")
        return self.client

    def write(self, msg: str) -> int:
        return self._connected_client().write(msg)

    def query(self, msg: str) -> str:
        return self._connected_client().query(msg).strip()

    def connect(self) -> None:
        if self.client is None:
            self.client = cast(
                MessageBasedResource,
                self.rm.open_resource(
                    self.uri,
                    timeout=self.timeout_ms,
                    write_termination="\n",
                    read_termination="\n",
                ),
            )

    def disconnect(self) -> None:
        client, self.client = self.client, None
        if client is not None:
            client.close()


class FunctionType(IntEnum):
    SINusoid = 1
    SQUare = 2
    RAMP = 3
    PULSe = 4
    NOISe = 5
    DC = 6
    SINC = 7
    EXPFall = 8
    HAVErsine = 9
    LOREnt = 10
    DUALtone = 11
    GAUSe = 12
    ECG = 13
    USER = 14
    HARMonic = 15


class MinMaxValue(IntEnum):
    MINimum = 1
    MAXimum = 2


class ArbitraryFunctionGenerator(SCPIDevice):
    @abstractmethod
    def getId(self) -> str:
        return ""

    @abstractmethod
    def enableOutput(self, ch: int, on: bool):
        pass

    @abstractmethod
    def setPhase(self, ch: int, phase: float):
        pass

    @abstractmethod
    def resetPhaseSync(self, ch: int):
        pass

    @abstractmethod
    def setAmplitude(self, ch: int, v: float):
        pass

    @abstractmethod
    def setFrequency(self, ch: int, f: float):
        pass

    @abstractmethod
    def setFunctionType(self, ch: int, wave: FunctionType):
        pass

    @abstractmethod
    def setOffset(self, ch: int, offset: float | MinMaxValue):
        pass

    @abstractmethod
    def setLoadImpedance(self, ch: int, z: float | MinMaxValue):
        pass

    # pulse
    @abstractmethod
    def setPulseDutyPeriod(self, ch: int, dp: float | MinMaxValue):
        pass

    # triangle
    @abstractmethod
    def setRampSymetry(self, ch: int, symetry: float | MinMaxValue):
        pass

    # squere
    @abstractmethod
    def setSquereDutyPeriod(self, ch: int, dp: float | MinMaxValue):
        pass

    # arb
    @abstractmethod
    def setArbitrarySamplingRate(self, ch: int, rate: int | MinMaxValue):
        pass


def floatMinMaxToStr(v: float | MinMaxValue) -> str:
    val = "0"
    if isinstance(v, MinMaxValue):
        val = v.name
    else:
        val = str(v)
    return val


def _channel(ch: int) -> int:
    if ch not in (1, 2):
        raise ValueError(f"Expected channel 1 or 2, got {ch}")
    return int(ch)


class HDG3000B(ArbitraryFunctionGenerator):
    """SCPI controls for the two output channels of the Hantek HDG3000B."""

    def _set_source(self, ch: int, header: str, value: float | MinMaxValue) -> int:
        return self.write(f"SOURce{_channel(ch)}:{header} {floatMinMaxToStr(value)}")

    def _get_source(self, ch: int, header: str) -> float:
        return float(self.query(f"SOURce{_channel(ch)}:{header}?"))

    def getId(self) -> str:
        return self.query("*IDN?")

    def enableOutput(self, ch: int, on: bool) -> int:
        return self.write(f"OUTPut{_channel(ch)} {'ON' if on else 'OFF'}")

    def getOutput(self, ch: int) -> bool:
        return {"ON": True, "OFF": False}[self.query(f"OUTPut{_channel(ch)}?").upper()]

    def setPhase(self, ch: int, phase: float | MinMaxValue) -> int:
        return self._set_source(ch, "PHASe", phase)

    def getPhase(self, ch: int) -> float:
        return self._get_source(ch, "PHASe")

    def resetPhaseSync(self, ch: int) -> int:
        return self.write(f"SOURce{_channel(ch)}:PHASe:SYNChronize")

    def setAmplitude(self, ch: int, v: float | MinMaxValue) -> int:
        """Set the peak-to-peak voltage."""
        return self._set_source(ch, "VOLTage", v)

    def getAmplitude(self, ch: int) -> float:
        return self._get_source(ch, "VOLTage")

    def setFrequency(self, ch: int, f: float | MinMaxValue) -> int:
        return self._set_source(ch, "FREQuency", f)

    def getFrequency(self, ch: int) -> float:
        return self._get_source(ch, "FREQuency")

    def setFunctionType(self, ch: int, wave: FunctionType) -> int:
        return self.write(f"SOURce{_channel(ch)}:FUNCtion {wave.name}")

    def getFunctionType(self, ch: int) -> str:
        return self.query(f"SOURce{_channel(ch)}:FUNCtion?")

    def setOffset(self, ch: int, offset: float | MinMaxValue) -> int:
        return self._set_source(ch, "VOLTage:OFFSet", offset)

    def getOffset(self, ch: int) -> float:
        return self._get_source(ch, "VOLTage:OFFSet")

    def setLoadImpedance(self, ch: int, z: float | MinMaxValue) -> int:
        """Set the configured load in ohms. Use float('inf') for High-Z."""
        value = "INF" if z == inf else floatMinMaxToStr(z)
        return self.write(f"OUTPut{_channel(ch)}:LOAD {value}")

    def getLoadImpedance(self, ch: int) -> float:
        return float(self.query(f"OUTPut{_channel(ch)}:LOAD?"))

    # This firmware uses DCYCle for both waveforms.
    def setPulseDutyPeriod(self, ch: int, dp: float | MinMaxValue) -> int:
        return self._set_source(ch, "FUNCtion:PULSe:DCYCle", dp)

    def getPulseDutyPeriod(self, ch: int) -> float:
        return self._get_source(ch, "FUNCtion:PULSe:DCYCle")

    def setRampSymetry(self, ch: int, symetry: float | MinMaxValue) -> int:
        return self._set_source(ch, "FUNCtion:RAMP:SYMMetry", symetry)

    def getRampSymetry(self, ch: int) -> float:
        return self._get_source(ch, "FUNCtion:RAMP:SYMMetry")

    def setSquereDutyPeriod(self, ch: int, dp: float | MinMaxValue) -> int:
        return self._set_source(ch, "FUNCtion:SQUare:DCYCle", dp)

    def getSquereDutyPeriod(self, ch: int) -> float:
        return self._get_source(ch, "FUNCtion:SQUare:DCYCle")

    def setArbitrarySamplingRate(self, ch: int, rate: int | MinMaxValue) -> int:
        """Send the documented SRATe divider and return the VISA write count.

        Firmware 2.0.0.1 was observed to accept the write but read back zero.
        """
        return self._set_source(ch, "FUNCtion:ARBitrary:SRATe", rate)

    def getArbitrarySamplingRate(self, ch: int) -> float:
        return self._get_source(ch, "FUNCtion:ARBitrary:SRATe")
