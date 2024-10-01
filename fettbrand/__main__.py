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


class UniformLocation(IntEnum):
    iTime = 0
    iPass = 1
    iResolution = 2
    iChannel0 = 3
    iChannel1 = 4


if __name__ == '__main__':
    pygame.init()

    parser: ArgumentParser = ArgumentParser()
    parser.add_argument('-t', default=0., type=float, dest='startTime')
    parser.add_argument('-f', action='store_true', dest='freeze')
    parser.add_argument('-r', dest='resolution')
    parser.add_argument('-m', action='store_true', dest='mute')
    args: Namespace = parser.parse_args()

    track: Playback = Playback()
    track.load_file(str(files(fettbrand) / 'music.mp3'))
    track.loop_at_end(True)

    resolution: tuple[int, int] = 16 * 40, 9 * 40
    # resolution: tuple[int, int] = 1920, 1080
    clock: pygame.time.Clock = pygame.time.Clock()
    screen: pygame.Surface = pygame.display.set_mode(resolution, pygame.DOUBLEBUF | pygame.OPENGL)

    framebuffers: list[int] = glGenFramebuffers(2)
    textures: list[int] = glGenTextures(2)

    shader: int = glCreateShader(GL_FRAGMENT_SHADER)
    glShaderSource(shader, (files(fettbrand) / 'graphics.frag').read_text())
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
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA32F, *resolution, 0, GL_RGBA, GL_FLOAT, None)
        glBindFramebuffer(GL_FRAMEBUFFER, framebuffers[index])
        glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, textures[index], 0)
        glUniform1i(UniformLocation.iChannel0.value + index, index)

    glUniform2f(UniformLocation.iResolution.value, *resolution)

    running: bool = True
    if args.freeze:
        track.pause()

    if args.mute:
        track.set_volume(0)

    track.play()
    track.seek(args.startTime)

    while running:
        glUniform1f(UniformLocation.iTime.value, track.curr_pos)
        for index in range(2):
            glBindFramebuffer(GL_FRAMEBUFFER, framebuffers[index])
            glUniform1i(UniformLocation.iPass.value, index)
            glRecti(-1,-1,1,1)

        glBindFramebuffer(GL_FRAMEBUFFER, 0)
        glUniform1i(UniformLocation.iPass.value, 2)
        glRecti(-1,-1,1,1)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                # Escape or Control+Q quits the preview.
                if event.key == pygame.K_ESCAPE or (event.key == pygame.K_q and pygame.key.get_mods() & pygame.KMOD_CTRL):
                    running = False
        
        clock.tick(60.)

    pygame.quit()
