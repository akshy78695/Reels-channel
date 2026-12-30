import sys; from PIL import Image
d,o,cols,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); fs=[int(x) for x in sys.argv[5:]]; a=[Image.open(f'{d}/{i:04d}.png').convert('RGB') for i in fs]; h=w*a[0].height//a[0].width; I=Image.new('RGB',(w*cols,h*-(-len(a)//cols))); [I.paste(x.resize((w,h)),(w*(i%cols),h*(i//cols))) for i,x in enumerate(a)]; I.save(o)
