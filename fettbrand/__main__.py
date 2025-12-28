# Attractor by Farbrausch
# 
# Copyright (C) 2024 Alexander Kraus <nr4@z10.info>
# 
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
# 
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
# 
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

# Note: Remove the annoying pygame message.
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'
import pygame
from OpenGL.GL import *
from importlib.resources import files
import fettbrand
from sys import exit
from enum import IntEnum
from argparse import *
from just_playback import Playback
from mido import (
    get_input_names,
    get_output_names,
    open_input,
    open_output,
    Message,
)
from pathlib import Path
from rtoml import loads, dumps
from math import pi
from glm import sin, smoothstep, fract, pow, mix


class UniformLocation(IntEnum):
    iSample = 0
    iPass = 1
    iResolution = 2
    iChannel0 = 3
    iChannel1 = 4
    iLastSourceOffset = 5
    iSimulationParameters = 6
    iFeedbackAmount = 7
    iScene = 8
    iPalette = 9
    iFadeToBlack = 10
    iSourceCount = 11
    iFeedbackIntensity = 12
    iSourceRadius = 13


if __name__ == '__main__':
    pygame.init()

    parser: ArgumentParser = ArgumentParser()
    parser.add_argument('-t', default=0., type=float, dest='startTime')
    parser.add_argument('-f', action='store_true', dest='freeze')
    parser.add_argument('-r', default='784x440', dest='resolution')
    parser.add_argument('-m', action='store_true', dest='mute')
    parser.add_argument('-s', action='store_true', dest='shader_override')
    args: Namespace = parser.parse_args()

    track: Playback = Playback()
    track.load_file(str(files(fettbrand) / 'music.mp3'))
    track.loop_at_end(True)

    # This is magic is taken from https://github.com/overtone/overtone/blob/master/src/overtone/device/midi/nanoKONTROL2.clj.
    SysExMagic: list[bytearray] = [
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
    midiInput = None
    hasNanoKontrol: bool = False
    for portName in get_input_names():
        if 'nanoKONTROL2' in portName:
            midiInput = open_input(portName)
            hasNanoKontrol = True
    midiOutput = None
    for portName in get_output_names():
        if 'nanoKONTROL2' in portName:
            midiOutput = open_output(portName)
    if hasNanoKontrol:
        for sysExMagic in SysExMagic:
            message: Message = Message.from_bytes(sysExMagic)
            midiOutput.send(message)

    resolution: tuple[int, int] = tuple(map(int, args.resolution.split('x')))
    # resolution: tuple[int, int] = 1920, 1080
    clock: pygame.time.Clock = pygame.time.Clock()
    screen: pygame.Surface = pygame.display.set_mode(resolution, pygame.DOUBLEBUF | pygame.OPENGL)

    framebuffers: list[int] = list(glGenFramebuffers(2))
    framebuffers.append(0)
    print(framebuffers)
    textures: list[int] = glGenTextures(2)

    shader: int = glCreateShader(GL_FRAGMENT_SHADER)
    if(args.shader_override):
        print("SHADER OVERRIDDEN")
    glShaderSource(shader, (((files(fettbrand) /'__init__.py').parent.parent / 'build' / 'minified.plain.frag') if args.shader_override else files(fettbrand) / 'graphics.frag').read_text())
    glCompileShader(shader)
    if glGetShaderiv(shader, GL_COMPILE_STATUS) != GL_TRUE:
        print(glGetShaderInfoLog(shader))
        exit(1)

    program: int = glCreateProgram()
    glAttachShader(program, shader)
    glLinkProgram(program)
    if glGetProgramiv(program, GL_LINK_STATUS) != GL_TRUE:
        print(glGetProgramInfoLog(program))
        exit(1)

    glUseProgram(program)

    for index in range(2):
        glActiveTexture(GL_TEXTURE0 + index)
        glBindTexture(GL_TEXTURE_2D, textures[index])
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_MIRRORED_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_MIRRORED_REPEAT)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA32F, *resolution, 0, GL_RGBA, GL_FLOAT, None)
        glBindFramebuffer(GL_FRAMEBUFFER, framebuffers[index])
        glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, textures[index], 0)
        glUniform1i(UniformLocation.iChannel0.value + index, index)

    glUniform2i(UniformLocation.iResolution.value, *resolution)

    running: bool = True

    track.play()
    track.seek(args.startTime)
    if args.mute:
        track.set_volume(0)
    if args.freeze:
        track.pause()

    parameters: list[float] = [0.] * 8

    while running:
        glUniform1i(UniformLocation.iSample.value, int(track.curr_pos * 44100))
        # ks: float = 8.*pow(sin(track.curr_pos * 2. * pi), 4.)
        # glUniform1f(UniformLocation.iKickSync.value, ks)
        for index in range(3):
            glBindFramebuffer(GL_FRAMEBUFFER, framebuffers[index])
            glUniform1i(UniformLocation.iPass.value, index)
            glRecti(-1,-1,1,1)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                # Escape or Control+Q quits the preview.
                if event.key == pygame.K_ESCAPE or (event.key == pygame.K_q and pygame.key.get_mods() & pygame.KMOD_CTRL):
                    running = False

                # F4 saves the params
                if event.key == pygame.K_F4:
                    # gluniform1f()
                    parameterFile: Path = files(fettbrand) / 'parameters.toml'
                    tomlObject: dict = loads(parameterFile.read_text()) if parameterFile.exists() else {
                        'parameters': [],
                    }
                    tomlObject['parameters'].append(parameters)
                    parameterFile.write_text(dumps(tomlObject, pretty=True))

        if hasNanoKontrol:
            for message in midiInput.iter_pending():
                if message.type == 'control_change':
                    if message.control < 8:
                        tracker_value: int = message.value
                        resulting_float: float = -1. + 2. * tracker_value / 0x7F
                        # shader_param: float = (round(.5 * (resulting_float + 1.) * 0xFF) - 2.) / 256.
                        shader_param = (round(.5 * (resulting_float + 1) * 256.) - 2.) * .5 - 1.
                        print('Parameter', message.control, '@', tracker_value, resulting_float, shader_param)
                        # (round(.5 * (iParamUnscaled + 1.) * 255.) - 2.) / 127.
                        parameters[message.control] = resulting_float
                        glUniform2f(UniformLocation.iLastSourceOffset.value, *parameters[:2])
                        glUniform2f(UniformLocation.iSimulationParameters.value, *parameters[2:4])
                        glUniform2f(UniformLocation.iFeedbackAmount.value, *parameters[4:6])
                        glUniform1f(UniformLocation.iFeedbackIntensity.value, parameters[6])
                        glUniform1f(UniformLocation.iSourceCount.value, parameters[7])
                        glUniform1f(UniformLocation.iFadeToBlack.value, 1.)

        clock.tick(60.)

    pygame.quit()
