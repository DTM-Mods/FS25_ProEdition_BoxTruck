"""Lay out unaltered editor captures for side-by-side review; no geometry retouching."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
H=Path(__file__).resolve().parent
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',27)
small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',20)
def sheet(name,items,cols=2):
    w,h=1016,548;rows=(len(items)+cols-1)//cols
    out=Image.new('RGB',(cols*w,rows*(h+55)),(26,29,33));d=ImageDraw.Draw(out)
    for i,(label,path) in enumerate(items):
        x=(i%cols)*w;y=(i//cols)*(h+55)
        d.text((x+18,y+12),label,font=font,fill=(237,239,242))
        im=Image.open(path).convert('RGB');im.thumbnail((w,h),Image.Resampling.LANCZOS)
        out.paste(im,(x+(w-im.width)//2,y+55+(h-im.height)//2))
    out.save(H/name)
sheet('comparison_before_after.png',[
 ('BEFORE - v5 block mockup',H.parent/'dump_v5_fliegl_gray/C1_zinc_with_asw271.png'),
 ('AFTER - v6 modeled body / same Fliegl reference',H/'07_with_fliegl.png')])
sheet('details_and_tipping.png',[
 ('Pressed panels, hinges, catches and galvanized finish',H/'02_side_hardware.png'),
 ('Tailgate frame and hinge hardware',H/'03_tailgate.png'),
 ('Rear tipping / telescopic ram',H/'05_rear_tipping.png'),
 ('Side tipping / open wall',H/'06_left_tipping.png')])
