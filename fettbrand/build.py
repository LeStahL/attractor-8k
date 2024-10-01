from argparse import *
from importlib.resources import files
from subprocess import run, CompletedProcess
import fettbrand
from pathlib import Path


if __name__ == '__main__':
    parser: ArgumentParser = ArgumentParser()
    parser.add_argument('-t', dest='target', choices=['debug', 'release', 'video'])
    parser.add_argument('-s', dest='sointuCompile')
    parser.add_argument('-m', dest='shaderMinifier')
    parser.add_argument('-n', default='nasm', dest='nasm')
    parser.add_argument('-c', dest='crinkler')
    parser.add_argument('-f', dest='ffmpeg')
    args: Namespace = parser.parse_args()

    # Generate build folder if not there
    buildFolder: Path = (files(fettbrand) / '__init__.py').parent.parent / 'build'
    if not buildFolder.exists():
        buildFolder.mkdir()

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
    