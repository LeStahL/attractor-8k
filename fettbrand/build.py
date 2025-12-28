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

from argparse import *
from importlib.resources import files
from subprocess import run, CompletedProcess
import fettbrand
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape, Template
from rtoml import loads

if __name__ == '__main__':
    # Generate build folder if not there
    buildFolder: Path = (files(fettbrand) / '__init__.py').parent.parent / 'build'
    if not buildFolder.exists():
        buildFolder.mkdir()

    parser: ArgumentParser = ArgumentParser()
    parser.add_argument('-t', dest='target', choices=['debug', 'release', 'video'])
    parser.add_argument('-s', dest='sointuCompile')
    parser.add_argument('-m', dest='shaderMinifier')
    parser.add_argument('-n', default='nasm', dest='nasm')
    parser.add_argument('-c', dest='crinkler')
    parser.add_argument('-f', dest='ffmpeg')
    args: Namespace = parser.parse_args()

    # Generate track assembly
    result: CompletedProcess = run([
        '{}'.format(str(Path(args.sointuCompile).absolute())),
        '-arch', '386',
        '-e', 'asm,inc',
        '-o', '{}'.format(str(buildFolder / 'music.asm')),
        '{}'.format(str(files(fettbrand) / 'music.yml')),
    ])

    # Minify shader
    result: CompletedProcess = run([
        '{}'.format(str(Path(args.shaderMinifier).absolute())),
        '{}'.format(str(files(fettbrand) / 'graphics.frag')),
        '-o', '{}'.format(str(buildFolder / 'graphics.inc')),
        '--format', 'nasm',
        # '--preserve-externals',
        '--preserve-all-globals',
        # '--no-renaming',
    ])

    # Assemble sources
    sourceFiles: list[Path] = [
        files(fettbrand) / 'intro.asm',
        buildFolder / 'music.asm',
    ]
    for sourceFile in sourceFiles:
        result: CompletedProcess = run([
            args.nasm,
            '-fwin32',
            '-Ox',
            '{}'.format(str(sourceFile)),
            '-o', '{}.obj'.format(buildFolder / sourceFile.stem),
            '-I', '{}'.format(str(buildFolder)),
        ])

    # Link with Crinkler
    result: CompletedProcess = run([
        args.crinkler,
        '/subsystem:windows',
        '/compmode:veryslow',
        *list(map(lambda sourceFile: '{}.obj'.format(buildFolder / sourceFile.stem), sourceFiles)),
        "C:\\Program Files (x86)\\Windows Kits\\10\\Lib\\10.0.22621.0\\um\\x86\\OpenGL32.Lib",
        "C:\\Program Files (x86)\\Windows Kits\\10\\Lib\\10.0.22621.0\\um\\x86\\kernel32.Lib",
        "C:\\Program Files (x86)\\Windows Kits\\10\\Lib\\10.0.22621.0\\um\\x86\\User32.Lib",
        "C:\\Program Files (x86)\\Windows Kits\\10\\Lib\\10.0.22621.0\\um\\x86\\Gdi32.Lib",
        "C:\\Program Files (x86)\\Windows Kits\\10\\Lib\\10.0.22621.0\\um\\x86\\WinMM.Lib",
        '/out:{}'.format(str(buildFolder / 'fettbrand.exe'))
        # /TINYIMPORT /UNSAFEIMPORT /UNALIGNCODE /REUSE:models
        # ::/COMPMODE:veryslow /HASHTRIES:2400 /ORDERTRIES:20000 /REUSEMODE:OFF ^
    ])
