import sys,glob; from PIL import Image
d=sys.argv[1]; fs=sorted(glob.glob(d+'/rgb/*.png')); I=[Image.open(f).convert('RGB') for f in fs]+[Image.open(f.replace('rgb','dep')).convert('RGB') for f in fs]; w,h=I[0].size; n=len(fs)
S=Image.new('RGB',(w*n,h*2)); [S.paste(a,(w*(i%n),h*(i//n))) for i,a in enumerate(I)]; S.save(d+'/s.png')
