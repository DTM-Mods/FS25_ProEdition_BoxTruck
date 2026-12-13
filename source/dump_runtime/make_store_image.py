# SUPERSEDED 2026-12-12 (Claude): the shop images (all three) are now made by
# previews/store_v7_same_background/make_store_v7.py --install (see-through background, same dark strip,
# no tank glow or wall holes). This script would bring back the old dump image; it stops instead.
raise SystemExit("superseded: run python -I previews/store_v7_same_background/make_store_v7.py --install")
from pathlib import Path
from PIL import Image,ImageChops,ImageDraw
R=Path(__file__).resolve().parents[2]
src=Image.open(R/'previews/dump_v10_full_taper/01_small_front.png').convert('RGB')
src=src.crop((8,8,src.width-8,src.height-45))
bg=src.getpixel((0,0));diff=ImageChops.difference(src,Image.new('RGB',src.size,bg))
channels=diff.split();mask=ImageChops.lighter(ImageChops.lighter(channels[0],channels[1]),channels[2])
candidate=mask.point(lambda p:255 if p<=3 else 0)
ImageDraw.floodfill(candidate,(0,0),128,thresh=0)
alpha=mask.point(lambda p:0 if p<=3 else 255)
src=src.convert('RGBA');src.putalpha(alpha);src=src.crop(alpha.getbbox())
src.thumbnail((470,402),Image.Resampling.LANCZOS)
out=Image.new('RGBA',(512,512),(0,0,0,0));out.alpha_composite(src,((512-src.width)//2,428-src.height))
# Retain the existing shop artwork's exact Pro Edition banner.
existing=Image.open(R/'store_flatbedTruck.dds').convert('RGBA')
out.alpha_composite(existing.crop((0,436,512,512)),(0,436))
out.save(R/'source/dump_runtime/store_dumpTruck.png')
out.save(R/'store_dumpTruck.dds',pixel_format='DXT5')
print('STORE_IMAGE_READY 512x512 BC3, no mipmaps')
