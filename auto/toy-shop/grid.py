import sys,glob; from PIL import Image,ImageDraw
d,o,cols,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); a=[f'{d}/{int(x):04d}.png' for x in sys.argv[5:]] or sorted(glob.glob(d+'/*.png')); h=w*16//9; I=Image.new('RGB',(w*cols,h*-(-len(a)//cols)))
for i,p in enumerate(a):
    try: x=Image.open(p).convert('RGB').resize((w,h))
    except Exception: continue
    ImageDraw.Draw(x).text((4,4),p[-8:-4],fill=(255,255,0)); I.paste(x,(w*(i%cols),h*(i//cols)))
I.save(o)
