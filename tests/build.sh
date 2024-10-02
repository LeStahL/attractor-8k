#!/bin/bash
../sointu/sointu-compile -arch 386 -e asm,inc -o build/sync.asm tests/sync.yml
nasm -felf32 tests/sync.asm -o build/sync.o -Ibuild/
nasm -felf32 build/sync.asm -o build/music.o -Ibuild/
ld -m elf_i386 build/music.o build/sync.o -o build/sync -z noexecstack -no-pie -lc
