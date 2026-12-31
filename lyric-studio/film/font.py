"""Makes the plain font files that the 3D films need from the web fonts of the package."""
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'node_modules/@fontsource-variable/archivo/files'

def make(name, weight, width):
    out = ROOT / 'work/fonts' / f'{name}.ttf'
    if not out.exists():
        out.parent.mkdir(parents=True, exist_ok=True)
        f = TTFont(SRC / 'archivo-latin-standard-normal.woff2'); f.flavor = None
        instantiateVariableFont(f, {'wght': weight, 'wdth': width}, inplace=True); f.save(out)
    return str(out)

if __name__ == '__main__':
    print(make('wide', 900, 125), make('narrow', 900, 62), make('small', 700, 112))
