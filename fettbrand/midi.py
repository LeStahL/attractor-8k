from mido import (
    get_input_names,
    get_output_names,
    open_input,
    open_output,
    Message,
)
from typing import Self, List, Tuple, Optional
from threading import Thread
from time import sleep
from enum import IntEnum, auto
from PyQt6.QtCore import QObject, pyqtSignal, QVariant
from datetime import datetime, timedelta


class NanoKontrol2Controls(IntEnum):
    Fader0 = 0
    Fader1 = 1
    Fader2 = 2
    Fader3 = 3
    Fader4 = 4
    Fader5 = 5
    Fader6 = 6
    Fader7 = 7
    Knob0 = 16
    Knob1 = 17
    Knob2 = 18
    Knob3 = 19
    Knob4 = 20
    Knob5 = 21
    Knob6 = 22
    Knob7 = 23
    SButton0 = 32
    SButton1 = 33
    SButton2 = 34
    SButton3 = 35
    SButton4 = 36
    SButton5 = 37
    SButton6 = 38
    SButton7 = 39
    Play = 41
    Stop = 42
    SkipBackward = 43
    SkipForward = 44
    Record = 45
    Cycle = 46
    MButton0 = 48
    MButton1 = 49
    MButton2 = 50
    MButton3 = 51
    MButton4 = 52
    MButton5 = 53
    MButton6 = 54
    MButton7 = 55
    RButton0 = 64
    RButton1 = 65
    RButton2 = 66
    RButton3 = 67
    RButton4 = 68
    RButton5 = 69
    RButton6 = 70
    RButton7 = 71


class PlaybackButtonState(IntEnum):
    Play = auto()
    Stop = auto()
    PlayBlinking = auto()


class MIDI(QObject):
    NanoKontrolName = 'nanoKONTROL2'
    BlinkInterval = 0.5
    ControllerCheckInterval = 1.0

    playTriggered = pyqtSignal()
    stopTriggered = pyqtSignal()
    fadersChanged = pyqtSignal(QVariant)
    faderChanged = pyqtSignal(QVariant, int)
    knobChanged = pyqtSignal(QVariant, int)
    forwardTriggered = pyqtSignal()
    backwardTriggered = pyqtSignal()
    cycleTriggered = pyqtSignal()
    buttonPressed = pyqtSignal(int)
    knobsChanged = pyqtSignal(QVariant)
    deviceDisconnected = pyqtSignal()
    deviceConnected = pyqtSignal()
    deviceFirstConnected = pyqtSignal()
    recordTriggered = pyqtSignal()

    # This is magic is taken from https://github.com/overtone/overtone/blob/master/src/overtone/device/midi/nanoKONTROL2.clj.
    SysExMagic = [
        bytearray.fromhex("F0 7E 7F 06 01 F7"),
        bytearray.fromhex("F0 42 40 00 01 13 00 1F 12 00 F7"),
        bytearray.fromhex("F0 7E 7F 06 01 F7"),
        bytearray.fromhex(
            "F0 42 40 00 01 13 00 7F 7F 02 03 05 40 00 00 00 "
            "01 10 01 00 00 00 00 7F 00 01 00 10 00 00 7F 00 "
            "01 00 20 00 7F 00 00 01 00 30 00 7F 00 00 01 00 "
            "40 00 7F 00 10 00 01 00 01 00 7F 00 01 00 00 11 "
            "00 7F 00 01 00 00 21 00 7F 00 01 00 31 00 00 7F "
            "00 01 00 41 00 00 7F 00 10 01 00 02 00 00 7F 00 "
            "01 00 12 00 7F 00 00 01 00 22 00 7F 00 00 01 00 "
            "32 00 7F 00 01 00 00 42 00 7F 00 10 01 00 00 03 "
            "00 7F 00 01 00 00 13 00 7F 00 01 00 23 00 00 7F "
            "00 01 00 33 00 00 7F 00 01 00 43 00 7F 00 00 10 "
            "01 00 04 00 7F 00 00 01 00 14 00 7F 00 00 01 00 "
            "24 00 7F 00 01 00 00 34 00 7F 00 01 00 00 44 00 "
            "7F 00 10 01 00 00 05 00 7F 00 01 00 15 00 00 7F "
            "00 01 00 25 00 00 7F 00 01 00 35 00 7F 00 00 01 "
            "00 45 00 7F 00 00 10 01 00 06 00 7F 00 00 01 00 "
            "16 00 7F 00 01 00 00 26 00 7F 00 01 00 00 36 00 "
            "7F 00 01 00 46 00 00 7F 00 10 01 00 07 00 00 7F "
            "00 01 00 17 00 00 7F 00 01 00 27 00 7F 00 00 01 "
            "00 37 00 7F 00 00 01 00 47 00 7F 00 10 00 01 00 "
            "3A 00 7F 00 01 00 00 3B 00 7F 00 01 00 00 2E 00 "
            "7F 00 01 00 3C 00 00 7F 00 01 00 3D 00 00 7F 00 "
            "01 00 3E 00 7F 00 00 01 00 2B 00 7F 00 00 01 00 "
            "2C 00 7F 00 01 00 00 2A 00 7F 00 01 00 00 29 00 "
            "7F 00 01 00 2D 00 00 7F 00 7F 7F 7F 7F 00 7F 00 "
            "00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 "
            "00 F7"
        ),
        bytearray.fromhex("F0 7E 7F 06 01 F7"),
        bytearray.fromhex("F0 42 40 00 01 13 00 1F 11 00 F7"),
    ]

    def __init__(self: Self) -> None:
        super().__init__()

        self._hasDevice: bool = False
        self._input = None
        self._output = None

        self._running: bool = True
        self._thread: Thread = Thread(target=self._run)
        self._faderValues: List[int] = [0] * 8
        self._knobValues: List[int] = [0] * 8

        self._lastBlinkTime: datetime = datetime.now()
        self._blinkState: bool = True
        self._playState: PlaybackButtonState = PlaybackButtonState.Play
        self._updatePlayState = False
        self._cycling: bool = True
        self._disabled: bool = False

        self._lastControllerCheck = datetime.now() - timedelta(seconds=2 * MIDI.ControllerCheckInterval)
        self._onceConnected = False

        # Poll intervall.
        self.pps: int = 50

    def _attemptConnection(self: Self) -> bool:
        for portName in get_input_names():
            if MIDI.NanoKontrolName in portName:
                self._input = open_input(portName)
                self._hasDevice = True

                for portName in get_output_names():
                    if MIDI.NanoKontrolName in portName:
                        self._output = open_output(portName)

                        return True
        return False

    def _nanoKontrolAvailable(self: Self) -> bool:
        for portName in get_input_names():
            if MIDI.NanoKontrolName in portName:
                return True
        return False

    def _initializeController(self: Self) -> None:
        for sysExMagic in MIDI.SysExMagic:
            message: Message = Message.from_bytes(sysExMagic)
            self._output.send(message)

        self.setButtonIllumination(NanoKontrol2Controls.Play, True)
        self.setButtonIllumination(NanoKontrol2Controls.Cycle, True)

    def switchCycleScenes(self: Self) -> None:
        self._cycling = not self._cycling
        self.setButtonIllumination(NanoKontrol2Controls.Cycle, self._cycling)

    def turnOffCycleScenes(self: Self) -> None:
        self._cycling = False
        self.setButtonIllumination(NanoKontrol2Controls.Cycle, False)

    def activateBlinking(self: Self) -> None:
        if self._playState == PlaybackButtonState.Play:
            self._playState = PlaybackButtonState.PlayBlinking
            self._updatePlayState = True

    def deactivateBlinking(self: Self) -> None:
        if self._playState == PlaybackButtonState.PlayBlinking:
            self._playState = PlaybackButtonState.Play
            self._updatePlayState = True

    def setPlayerState(self: Self, state: PlaybackButtonState) -> None:
        self._playState = state
        self._updatePlayState = True

    def startNonblocking(self: Self) -> None:
        self._thread.start()

    def stop(self: Self) -> None:
        self._running = False

    def _run(self: Self) -> int:
        sleep(1)
        while self._running:
            if self._input is None:
                if self._attemptConnection():
                    self._initializeController()
                    print("Connected MIDI.")
                    if self._onceConnected:
                        self.deviceConnected.emit()
                    else:
                        self._onceConnected = True
                        self.deviceFirstConnected.emit()

                else:
                    sleep(1. / self.pps)
                    continue

            if (datetime.now() - self._lastControllerCheck).total_seconds() > MIDI.ControllerCheckInterval:
                self._lastControllerCheck = datetime.now()
                if not self._nanoKontrolAvailable():
                    if self._onceConnected:
                        self.deviceDisconnected.emit()
                        print("Disconnected MIDI.")
                        self._input.close()
                        self._output.close()
                        self._input = None
                    
                    sleep(1. / self.pps)
                    continue

            for message in self._input.iter_pending():
                if message.type == 'sysex':
                    continue
                                
                if message.type == 'control_change':
                    if message.control < NanoKontrol2Controls.Fader0.value + 8 and message.control >= NanoKontrol2Controls.Fader0.value:
                        offset: int = message.control - NanoKontrol2Controls.Fader0.value
                            
                        self.setButtonIllumination(NanoKontrol2Controls.SButton0, False, offset)
                        self.setButtonIllumination(NanoKontrol2Controls.MButton0, False, offset)
                        self.setButtonIllumination(NanoKontrol2Controls.RButton0, False, offset)
                        
                        self._faderValues[message.control] = message.value
                        self.fadersChanged.emit(self._faderValues)
                        self.faderChanged.emit(NanoKontrol2Controls(message.control), message.value)
                    elif message.control < NanoKontrol2Controls.Knob0.value + 8 and message.control >= NanoKontrol2Controls.Knob0.value:
                        self._knobValues[message.control - NanoKontrol2Controls.Knob0.value] = message.value
                        self.knobsChanged.emit(self._knobValues)
                        self.knobChanged.emit(NanoKontrol2Controls(message.control), message.value)
                    elif message.control < NanoKontrol2Controls.SButton0.value + 8 and message.control >= NanoKontrol2Controls.SButton0.value:
                        if message.value == 127:
                            offset: int = message.control - NanoKontrol2Controls.SButton0.value
                            
                            self.setButtonIllumination(NanoKontrol2Controls.SButton0, True, offset)
                            self.setButtonIllumination(NanoKontrol2Controls.MButton0, False, offset)
                            self.setButtonIllumination(NanoKontrol2Controls.RButton0, False, offset)

                            self.buttonPressed.emit(message.control)
                    elif message.control == NanoKontrol2Controls.Play.value:
                        if message.value == 127:
                            self.setPlayerState(PlaybackButtonState.Play)
                            self.playTriggered.emit()
                            self.buttonPressed.emit(message.control)
                    elif message.control == NanoKontrol2Controls.Stop.value:
                        if message.value == 127:
                            self.setPlayerState(PlaybackButtonState.Stop)
                            self.stopTriggered.emit()
                            self.buttonPressed.emit(message.control)
                    elif message.control == NanoKontrol2Controls.SkipBackward.value:
                        if message.value == 127:
                            self.backwardTriggered.emit()
                            self.buttonPressed.emit(message.control)
                    elif message.control == NanoKontrol2Controls.SkipForward.value:
                        if message.value == 127:
                            self.forwardTriggered.emit()
                            self.buttonPressed.emit(message.control)
                    elif message.control == NanoKontrol2Controls.Record.value:
                        if message.value == 127:
                            self.recordTriggered.emit()
                            self.buttonPressed.emit(message.control)
                    elif message.control == NanoKontrol2Controls.Cycle.value:
                        if message.value == 127:
                            self.switchCycleScenes()
                            self.cycleTriggered.emit()
                            self.buttonPressed.emit(message.control)
                    elif message.control < NanoKontrol2Controls.MButton0.value + 8 and message.control >= NanoKontrol2Controls.MButton0.value:
                        if message.value == 127:
                            offset: int = message.control - NanoKontrol2Controls.MButton0.value
                            
                            self.setButtonIllumination(NanoKontrol2Controls.SButton0, False, offset)
                            self.setButtonIllumination(NanoKontrol2Controls.MButton0, True, offset)
                            self.setButtonIllumination(NanoKontrol2Controls.RButton0, False, offset)

                            self.buttonPressed.emit(message.control)
                    elif message.control < NanoKontrol2Controls.RButton0.value + 8 and message.control >= NanoKontrol2Controls.RButton0.value:
                        if message.value == 127:
                            offset: int = message.control - NanoKontrol2Controls.RButton0.value
                            
                            self.setButtonIllumination(NanoKontrol2Controls.SButton0, False, offset)
                            self.setButtonIllumination(NanoKontrol2Controls.MButton0, False, offset)
                            self.setButtonIllumination(NanoKontrol2Controls.RButton0, True, offset)

                            self.buttonPressed.emit(message.control)
                    else:
                        print("IN", message)

            if (datetime.now() - self._lastBlinkTime).total_seconds() > MIDI.BlinkInterval:
                self._blinkState = not self._blinkState
                self._lastBlinkTime = datetime.now()
                self._updatePlayState = True

            if self._updatePlayState:
                if self._playState == PlaybackButtonState.PlayBlinking:
                    self.setButtonIllumination(NanoKontrol2Controls.Stop, False)
                    self.setButtonIllumination(NanoKontrol2Controls.Play, not self._blinkState)
                elif self._playState == PlaybackButtonState.Play:
                    self.setButtonIllumination(NanoKontrol2Controls.Stop, False)
                    self.setButtonIllumination(NanoKontrol2Controls.Play, True)
                elif self._playState == PlaybackButtonState.Stop:
                    self.setButtonIllumination(NanoKontrol2Controls.Stop, True)
                    self.setButtonIllumination(NanoKontrol2Controls.Play, False)

                self._updatePlayState = False

            sleep(1. / self.pps)

        if self._input is not None:
            self._input.close()

        if self._output is not None:
            self.resetIllumination()
            self._output.close()

        return 0
    
    def resetIllumination(self: Self) -> None:
        self.setButtonIllumination(NanoKontrol2Controls.Play, False)
        self.setButtonIllumination(NanoKontrol2Controls.Stop, False)
        self.setButtonIllumination(NanoKontrol2Controls.Cycle, False)

        for offset in range(8):
            self.setButtonIllumination(NanoKontrol2Controls.SButton0, False, offset)
            self.setButtonIllumination(NanoKontrol2Controls.MButton0, False, offset)
            self.setButtonIllumination(NanoKontrol2Controls.RButton0, False, offset)


    def setButtonIllumination(self: Self, button: NanoKontrol2Controls, on: bool, offset: int = 0) -> None:
        outmsg = Message('control_change', channel=0, control=button.value + offset, value=127 if on else 0)
        if self._hasDevice:
            self._output.send(outmsg)
