from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
H=Path(__file__).resolve().parent
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',28)
out=Image.new('RGB',(2032,603),(26,29,33));d=ImageDraw.Draw(out)
items=[('CLOSED - hinges on the marked split line',H/'02_side_closed.png'),('OPEN - lower door only / upper wall stays fixed',H/'03_lower_door_open.png')]
for i,(label,path) in enumerate(items):
    d.text((i*1016+18,12),label,font=font,fill=(237,239,242))
    im=Image.open(path).convert('RGB');im.thumbnail((1016,548),Image.Resampling.LANCZOS)
    out.paste(im,(i*1016+(1016-im.width)//2,55+(548-im.height)//2))
out.save(H/'large_lower_door_closed_open.png')
