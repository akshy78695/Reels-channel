import subprocess,sys,numpy as np
for p in sys.argv[1:]:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    if len(x)<100: print(p,'??'); continue
    e=np.sqrt(np.convolve(x*x,np.ones(480)/480,'same'))[::480]; pk=e.max(); on=np.argmax(e>pk*.1)/100
    print(p.split('/')[-1][:34].ljust(34),f'{len(x)/48000:6.2f}s on {on:5.2f} rms {20*np.log10(pk+1e-9):6.1f}', ''.join('_.:-=+*#%@'[int(min(9,9*v/pk))] for v in e[np.linspace(0,len(e)-1,48).astype(int)]))
