"""Preview only: small bucket cheek triangles taper to the bucket midpoint."""
from pathlib import Path
previous=Path(__file__).resolve().parent.parent/'dump_v8_both_shields/build_v8.py'
text=previous.read_text()
old='cheekRear=cheekFront-(cheekTop-cheekBottom)'
assert old in text
text=text.replace(old,'cheekRear=(FRONT+REAR)/2')
exec(compile(text,str(previous),'exec'),globals())
