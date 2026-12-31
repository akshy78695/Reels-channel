cd /home/user/ts; rm -f /home/user/out/ch[123].png
(RZ=38 OP=.5 python3 t_ch.py /home/user/out/ch1.png 480 16; RZ=130 python3 t_ch.py /home/user/out/ch2.png 480 16; CU=1 RZ=25 OP=.0 python3 t_ch.py /home/user/out/ch3.png 480 16) 2>&1 | grep -vE "^(Fra|Saved| Time)" | tail -12
python3 -c "
from PIL import Image
I=Image.new('RGB',(1440,480))
for i in range(3): I.paste(Image.open(f'/home/user/out/ch{i+1}.png').convert('RGB'),(480*i,0))
I.save('/home/user/out/ch.png')"
