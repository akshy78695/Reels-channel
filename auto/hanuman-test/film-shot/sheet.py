import sys; from PIL import Image
o,d,*F=sys.argv[1:]; I=[Image.open(f'{d}/{int(f):04d}.png').convert('RGB') for f in F]; w,h=I[0].size; s=Image.new('RGB',(w*len(I),h)); [s.paste(q,(w*i,0)) for i,q in enumerate(I)]; s.save(o)
