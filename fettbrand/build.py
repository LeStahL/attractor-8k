from argparse import *
from importlib.resources import files


if __name__ == '__main__':
    parser: ArgumentParser = ArgumentParser()
    parser.add_argument('-t', dest='target', choices=['debug', 'release', 'video'])
    parser.add_argument('-s', dest='sointuCompile')
    parser.add_argument('-m', dest='shaderMinifier')
    parser.add_argument('-n', dest='nasm')
    parser.add_argument('-c', dest='crinkler')
    args: Namespace = parser.parse_args()

    