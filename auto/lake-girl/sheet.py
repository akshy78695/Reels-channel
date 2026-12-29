import sys; from PIL import Image
out,cols,*fs=sys.argv[1:]; cols=int(cols); I=[Image.open(f).convert('RGB') for f in fs]; w,h=I[0].size; s=Image.new('RGB',(w*cols,h*((len(I)+cols-1)//cols)))
for k,i in enumerate(I): s.paste(i.resize((w,h)),(w*(k%cols),h*(k//cols)))
s.save(out)
