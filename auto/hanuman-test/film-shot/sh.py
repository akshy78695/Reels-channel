import sys,glob; from PIL import Image
d,o=sys.argv[1:3]; R=[sorted(glob.glob(f'{d}/{k}/*.png')) for k in('rgb','dep')]; w,h=Image.open(R[0][0]).size; k=260/w; s=Image.new('RGB',(260*len(R[0]),int(h*k)*2)); [s.paste(Image.open(f).convert('RGB').resize((260,int(h*k))),(260*i,int(h*k)*j)) for j in(0,1) for i,f in enumerate(R[j])]; s.save(o)
