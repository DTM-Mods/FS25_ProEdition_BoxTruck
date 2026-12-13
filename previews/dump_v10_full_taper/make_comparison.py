from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
H=Path(__file__).resolve().parent
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',28)
out=Image.new('RGB',(2032,603),(26,29,33));d=ImageDraw.Draw(out)
items=[('BEFORE - halfway taper',H.parent/'dump_v9_halfway_cheeks/02_halfway_side.png'),('MOCK-UP - one continuous taper to the rear',H/'02_full_taper_side.png')]
for i,(label,path) in enumerate(items):
    d.text((i*1016+18,12),label,font=font,fill=(237,239,242))
    im=Image.open(path).convert('RGB');im.thumbnail((1016,548),Image.Resampling.LANCZOS)
    out.paste(im,(i*1016+(1016-im.width)//2,55+(548-im.height)//2))
out.save(H/'comparison_halfway_vs_full.png')
