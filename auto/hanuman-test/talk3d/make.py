"""Rough talking scene -> three jobs for the video model (45 pictures each, 5 shared). Also a small rough clip with sound."""
import json,os,subprocess,shutil,cv2,numpy as np
R='/home/user/roll2'; O='/home/user/job'; n=125
def ctl(k):
    d=cv2.imread(f'{R}/dep/{k:04d}.png',0).astype(np.float32); d=cv2.resize(d,(384,672),interpolation=cv2.INTER_AREA); near=cv2.GaussianBlur((d>120).astype(np.float32),(0,0),2); hi=d-cv2.GaussianBlur(d,(0,0),7); return np.clip(d+near*np.clip(hi*2.2,-38,38),0,255).astype(np.uint8)   # face relief made clearer, so the mouth follows
P=("One continuous film shot at night in a war camp. A strong, handsome, furry monkey-faced young hero with golden-brown fur on his face and body, a crown of gold leaves, big amber eyes, long dark hair, a red tilak line, brown rudraksha beads and a thin white cotton thread across his chest holds up a colossal rock with one raised arm and a golden mace in the other hand. {} His whole body acts: shoulders, chest, hips and arms shift under the weight. Warm firelight, moonlit rim light, detailed soft fur, blurred tents and campfires behind, top-quality 3D animated feature film, natural smooth movement")
A=["He bows shyly to someone, talks with a warm innocent smile, then puffs his chest with pride and lifts the rock a little.","The rock slips and he stumbles, looks up with a gasp, and a small glowing green leaf drifts down and lands softly on his nose. He looks at it cross-eyed.","A small green leaf rests on his nose. He shrugs one shoulder, talks sheepishly, glances up at the rock and breaks into a wide innocent grin."]
base=json.load(open('/home/claude/reels-channel/auto/hanuman-test/move/shot14b/job.json'))
for i in range(3):
    a=1+40*i; J=f'{O}/talk{i+1}'; os.makedirs(J+'/known',exist_ok=True); w=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','gray','-s','384x672','-r','16','-i','-','-c:v','libx264','-crf','8','-pix_fmt','yuv420p',J+'/control.mp4'],stdin=subprocess.PIPE)
    for k in range(a,a+45): w.stdin.write(ctl(k).tobytes())
    w.stdin.close(); w.wait(); shutil.copy('/home/user/tk/face_new.png',J+'/face.png'); shutil.copy('/home/claude/reels-channel/auto/hanuman-test/move/shot14b/place.png',J+'/place.png')
    json.dump({**base,'prompt':P.format(A[i]),'refs':['face.png','place.png'],'frames':45,'scale':.85,'rough_first':a,'join':'copy the last 5 finished pictures of the job before into known/0000..0004.png' if i else ''},open(J+'/job.json','w'),indent=1)
subprocess.run(['ffmpeg','-y','-v','error','-framerate','16','-i',R+'/rgb/%04d.png','-ss','3.3','-i','/home/user/out/mix.wav','-vf','scale=768:-2:flags=lanczos,format=yuv420p','-c:v','libx264','-crf','16','-c:a','aac','-shortest','-movflags','+faststart',O+'/rough.mp4'])
