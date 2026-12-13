from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
H=Path(__file__).resolve().parent
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',28)
def pair(name,items):
    out=Image.new('RGB',(2032,603),(26,29,33));d=ImageDraw.Draw(out)
    for i,(label,path) in enumerate(items):
        d.text((i*1016+18,12),label,font=font,fill=(237,239,242))
        im=Image.open(path).convert('RGB');im.thumbnail((1016,548),Image.Resampling.LANCZOS)
        out.paste(im,(i*1016+(1016-im.width)//2,55+(548-im.height)//2))
    out.save(H/name)
pair('comparison_v6_v7.png',[
    ('BEFORE - v6 high body',H.parent/'dump_v6_detailed/04_high_body.png'),
    ('AFTER - v7 walls and tailgate raised to shield',H/'03_raised_tailgate.png')])
pair('cab_shield_views.png',[
    ('Clipped front corners / folded shield edges',H/'07_shield_closeup.png'),
    ('Cab coverage / matching body height',H/'02_side_height.png')])
