"""Three looks for our Hanuman, all handsome, innocent and strong. LOOK=1|2|3 picks one."""
import os
N_=int(os.environ.get('LOOK','1'))
#            face: half width, hairline above the eyes, lower edge under the mouth, depth
L={
1:dict(name='golden vanar prince',mz=.34,puff=.30,nosef=.10,ease=.05,EYS=1.42,HS=1.32,legk=1.05,fx=(.05,.05),brow=.25,jaw=.25,earg=.22,chub=.25,nose={},
   extra={'nose-scale-horiz-incr':.15,'nose-scale-vert-decr':.10,'ear-shape-pointed':.6,'ear-wing-incr':.4},
   SKIN=(.56,.245,.080),MUZ=(.68,.335,.160),FURC=(.36,.125,.022),CREAM=(.40,.150,.034),HAIR=(.27,.088,.016),mzc=.5,blush=.30,nosec=.30,face=(.0575,.083,.0265,.040),bodyfur=.0,ruff=.006,crownhair=.0,
   browL=(.017,.068,.0085,.0031,.0105,3400),beard=.0125,browC=(.10,.032,.008),hairlen=.40,hairwave=.0105,hairvol=1.05,hairfront=.6,crown='mukut',tilak='line',cloth=(.52,.040,.010),sash=(.86,.42,.045),shawl=False,garland=False,dlo=.375,dfull=.8,pan=(.10,.17,.40,8),FURB=1),
2:dict(name='divine human face',mz=.0,puff=.0,nosef=.0,ease=.0,EYS=1.38,HS=1.28,legk=1.09,fx=(.03,.03),brow=.2,jaw=.50,earg=.0,chub=.1,nose={},
   extra={},
   SKIN=(.53,.250,.120),MUZ=(.55,.265,.130),FURC=(.10,.035,.010),CREAM=(.10,.035,.010),HAIR=(.030,.012,.007),mzc=.2,blush=.28,nosec=.22,face=(.0615,.083,.080,.040),bodyfur=.0,ruff=.0,crownhair=.0,
   browL=(.017,.068,.0080,.0029,.0100,3400),beard=0,browC=(.022,.009,.005),hairlen=.46,hairwave=.0085,hairvol=.9,hairfront=.8,crown='tall',tilak='u',cloth=(.82,.37,.030),sash=(.60,.035,.018),shawl=True,garland=True,dlo=.215,dfull=1.15,pan=(.11,.24,.20,10)),
3:dict(name='warrior',mz=.0,puff=.0,nosef=.0,ease=.0,EYS=1.34,HS=1.22,legk=1.10,fx=(.03,.02),brow=.45,jaw=.70,earg=.05,chub=.0,nose={},
   extra={'nose-scale-horiz-incr':.05,'chin-width-incr':.55,'chin-bones-incr':.7,'torso-vshape-incr':1.,'torso-scale-horiz-incr':1.,'torso-scale-depth-incr':.8,'torso-muscle-pectoral-incr':1.5,'measure-shoulder-dist-incr':1.,'upperarm-scale-horiz-incr':.9,'upperarm-scale-depth-incr':.9,'lowerarm-scale-horiz-incr':.7,'lowerarm-scale-depth-incr':.7,'neck-scale-horiz-incr':1.},
   SKIN=(.50,.225,.105),MUZ=(.52,.240,.115),FURC=(.17,.050,.012),CREAM=(.22,.075,.018),HAIR=(.115,.036,.010),mzc=.3,blush=.22,nosec=.22,face=(.0600,.083,.019,.040),bodyfur=.0,ruff=.0,crownhair=.0,
   browL=(.016,.069,.0070,.0034,.0110,4000),moust=1,beard=.0065,browC=(.050,.016,.006),hairlen=.31,hairwave=.0070,hairvol=1.15,hairfront=.2,crown='diadem',tilak='line',cloth=(.150,.010,.010),sash=(.86,.42,.045),shawl=False,garland=False,cut=1.25,dlo=.335,dfull=1.0,pan=(.09,.15,.36,7)),
}[N_]
