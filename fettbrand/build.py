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
    parser.add_argument('-p', default=str(files(fettbrand) / 'parameters.toml'), dest='parametersFile')
    args: Namespace = parser.parse_args()

    # Generate parameters assembly
    environment: Environment = Environment(
        loader=FileSystemLoader(
            (files(fettbrand) / '__init__.py').parent,
        ),
        autoescape=select_autoescape(),
        keep_trailing_newline=True,
    )
    parametersASMTemplate: Template = environment.get_template('parameters.asm.j2')
    (buildFolder / 'parameters.inc').write_text(parametersASMTemplate.render(
        parameterSets=list(map(
            lambda parameterSet: ', '.join(map(
                lambda parameter: '__float32__({:.6f})'.format(parameter),
                parameterSet,
            )),
            loads(Path(args.parametersFile).read_text())['parameters'],
        )),
    ))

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
    result: CompletedProcess = run([
        args.crinkler,
        '/subsystem:windows',
        *list(map(lambda sourceFile: '{}.obj'.format(buildFolder / sourceFile.stem), sourceFiles)),
        "C:\\Program Files (x86)\\Windows Kits\\10\\Lib\\10.0.10240.0\\um\\x86\\OpenGL32.Lib",
        "C:\\Program Files (x86)\\Windows Kits\\10\\Lib\\10.0.10240.0\\um\\x86\\kernel32.Lib",
        "C:\\Program Files (x86)\\Windows Kits\\10\\Lib\\10.0.10240.0\\um\\x86\\User32.Lib",
        "C:\\Program Files (x86)\\Windows Kits\\10\\Lib\\10.0.10240.0\\um\\x86\\Gdi32.Lib",
        "C:\\Program Files (x86)\\Windows Kits\\10\\Lib\\10.0.10240.0\\um\\x86\\WinMM.Lib",
        '/out:{}'.format(str(buildFolder / 'fettbrand.exe'))
        # /TINYIMPORT /UNSAFEIMPORT /UNALIGNCODE /REUSE:models
        # ::/COMPMODE:veryslow /HASHTRIES:2400 /ORDERTRIES:20000 /REUSEMODE:OFF ^
    ])