import sys; sys.path.insert(0,'/home/user/ts'); import act1
# frames at given fractions of each shot: mids.py 0.2 0.8 [shots,...]
fr=[float(x) for x in sys.argv[1].split(',')]; sh=sys.argv[2].split(',') if len(sys.argv)>2 else [n for n,_ in act1.SHOTS]
print(' '.join(str(int(round((act1.ST[s][0]+act1.ST[s][1]*f)*24))+1) for s in sh for f in fr))
