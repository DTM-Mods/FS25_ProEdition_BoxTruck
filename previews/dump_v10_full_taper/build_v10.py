"""Preview: one uninterrupted small-body cheek taper to the rear of the bucket."""
from pathlib import Path
previous=Path(__file__).resolve().parent.parent/'dump_v8_both_shields/build_v8.py'
text=previous.read_text()
old='cheekRear=cheekFront-(cheekTop-cheekBottom)'
assert old in text
# Rear edge of the side wall, immediately ahead of the existing rear corner post.
text=text.replace(old,'cheekRear=REAR+.09')
exec(compile(text,str(previous),'exec'),globals())
