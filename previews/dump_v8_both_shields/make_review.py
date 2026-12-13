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
pair('both_versions.png',[
    ('SMALL - cab shield with 45-degree side plates',H/'01_small_front.png'),
    ('LARGE - full-height body with cab shield',H/'05_large_front.png')])
pair('small_side_plate.png',[
    ('Low walls retained / diagonal transition',H/'02_small_side_45.png'),
    ('Welded cheek plate and shield return',H/'03_welded_plate.png')])
