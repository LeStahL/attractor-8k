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

from construct import Float32n, GreedyRange, Array, Struct
from importlib.resources import files
import fettbrand
from matplotlib.pyplot import plot, show

LOWER = -0.96875
UPPER = 2.984375

if __name__ == '__main__':
    result = Struct("syncRow" / GreedyRange(Array(12, Float32n))).parse(((files(fettbrand) / '__init__.py').parent.parent / 'syncTracks').read_bytes())
    groups = list(map(lambda line: (list(line)), result['syncRow']))
    
    p0 = []
    pa = []
    for group in groups:
        d = 5
        p0.append(group[d])
        pa.append(((group[d] + 1) / 4 * 256 - 2) / 254)
        
    print(p0)
    print(pa)
    plot(p0)
    plot(pa)
    
    # plot(groups, label=list(map(str, range(12))))
    show()
    input()


    # SU_NUMSYNCS=9
    # SYNC_DELAY=0
    # offset = 0
    # sync = []
    # for sample in range(44100):
    #     sync.append(SU_NUMSYNCS * ((sample + SYNC_DELAY) >> 8) + offset)
    # print(sync[:1000])