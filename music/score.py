#!/usr/bin/env python3
"""AETHER ONE • Blue Meridian
An original score in D / B minor, 38 measures in 4/4, 120 BPM.
Usage: python score.py [output.wav]. 48 kHz stereo throughout.
No recorded samples, plug-ins, or synthesizer presets.
"""
from pathlib import Path
import sys
from functools import lru_cache
import numpy as np
from scipy import signal, ndimage
from scipy.io.wavfile import write

SR, END, TAU = 48000, 76, 2*np.pi
rng = np.random.default_rng(2078)
rnd = rng.uniform
sin, exp, pi = np.sin, np.exp, np.pi
music, beat, foley, room, echoes = [np.zeros((END*SR,2), 'f') for _ in range(5)]

def hz(m):
    return 440*2**((m-69)/12)

def clock(d):
    return np.arange(round(SR*d),dtype='f')/SR

def ramp(t):
    x=np.clip(t,0,1)
    return x*x*(3-2*x)

def edges(t,a=.002,r=.03):
    return ramp(t/a)*ramp((t[-1]-t)/r)

def filt(x,cut,kind='lowpass',order=2):
    sos=signal.butter(order,cut,btype=kind,fs=SR,output='sos')
    return signal.sosfilt(sos,x,axis=0).astype('f')

def noise(t,lo,hi):
    x=filt(rng.standard_normal(len(t),dtype='f'),[lo,hi],'bandpass')
    return x/np.sqrt(np.mean(x*x)+1.e-12)

def put(t,x,g,p=0,wet=0,echo=0,bus=music):
    i=round(t*SR)
    if i<0: x=x[-i:]; i=0
    if i>=len(bus): return
    x=x[:len(bus)-i]
    if x.ndim==1:
        ang=(1+p)*pi/4
        x=x[:,None]*np.array([np.cos(ang)*g,np.sin(ang)*g],dtype='f')
    else:
        x=x*g
    j=i+len(x)
    bus[i:j]+=x
    if wet: room[i:j]+=wet*x
    if echo: echoes[i:j]+=echo*x

# Air columns, strings and wordless voices share a bank of band-limited
# periodic waveforms. Formant frequencies stay fixed as pitches change.
@lru_cache(None)
def period(note,kind):
    f=hz(note)
    n=4096
    k=np.arange(1,min(int(15500/f),n//2))
    u=k*f
    def bell(fr,width):
        return np.exp(-.5*((u-fr)/width)**2)
    if kind=='silk':
        a=k**-1.18*(.67+bell(520,182)+.7*bell(2300,710))*exp(-u/5700)
    elif kind=='vowel':
        a=(.33+1.4*bell(480,115)+.7*bell(960,140)+.50*bell(2500,250))/k**1.12*exp(-u/3900)
    elif kind=='horn':
        a=(1+1.5*bell(630,240))/k**1.25*exp(-u/3000)
    elif kind=='bow':
        a=(1+.45*bell(2700,570))/k**1.10*exp(-u/7000)
    else: # analog
        a=k**-1.32*exp(-u/680)
    h=np.zeros(n//2+1,complex)
    h[k]=a*exp(1j*rnd(-1.3,1.3,len(k)))
    x=np.fft.irfft(h)
    return (x/np.sqrt(2*np.mean(x*x))).astype('f')

def sustained(at,n,d,g,kind='silk',pan=0,attack=.24,release=.65,wet=.45):
    t=clock(d+release)
    env=edges(t,attack,release)*(.82+.18*ramp((t-.25*d)/(.75*d)))
    f=hz(n)
    a=period(n,kind)
    width=.48 if kind!='horn' else .26
    det=.0038 if kind!='horn' else .0017
    for sign in (-1,1):
        phase=f*(t*(1+sign*det)+.00016*sin(TAU*rnd(.32,.78)*t)+.000064*sin(TAU*rnd(4.6,5.65)*t))+rnd(0,1)
        x=a[(phase*4096).astype('i')&4095]
        put(at,x*env,g*.68,np.clip(pan+sign*width,-1,1),wet)

def foundation(at,n,d,g,artic=.0):
    t=clock(d+.19)
    f=hz(n)
    phi=TAU*f*(t+.0014*(1-exp(-t*62)))
    low=sin(phi)+.31*sin(2*phi)+.15*sin(3*phi)+.07*sin(4*phi)
    swell=(.97-.17*artic+.25*exp(-t*3))*edges(t,.048,.19)
    put(at,low*swell,g)
    x=period(n+12,'analog')[(t*(2*f*4096)).astype('i')&4095]
    put(at,x*swell,g*.25,0,.12)

def glass(at,n,g,pan=0,tau=.42,wet=.44,echo=.28,edge=1,bus=music):
    # Slightly inharmonic, progressively shorter overtones + a felt transient.
    t=clock(4*tau+.09)
    phi=t*(TAU*hz(n))
    x=sin(phi)+.24*sin(phi*1.0021)
    x+=edge*(.52*sin(phi*2.0008)*exp(-t/tau)+.25*sin(phi*3.0074)*exp(-3*t/tau)
          +.12*sin(phi*5.07)*exp(-10*t/tau)+.065*sin(phi*7.19)*exp(-15*t/tau))
    x+=.078*noise(t,900,5800)*exp(-145*t)
    put(at,x*exp(-t/tau)*edges(t,.006 if tau>.35 else .002,.08),g,pan,wet,echo,bus)

def chop(at,n,g,p=0,d=.15):
    # Spiccato strings, panned by register, with a soft bow scrape.
    t=clock(d+.14)
    f=hz(n)
    a=period(n,'bow')
    x=a[(4096*f*t*1.002).astype('i')&4095]+a[(4096*f*t*.996+1103).astype('i')&4095]
    x+=.16*noise(t,1500,6200)*exp(-t*35)
    put(at,x*edges(t,.027,.132)*exp(-4*t),g,p,.4)

def kick(at,g=1,boom=0):
    t=clock(.48+.82*boom)
    f=46.25 if boom else 49
    x=sin(TAU*(t*f+1.18*(1-exp(-t*70))+.71*(1-exp(-t*15))))*exp(-t*(8.5-5.5*boom))
    x=np.tanh(x*1.48)+.14*exp(-t*140)*noise(t,600,4900)
    put(at,x*edges(t,.001,.08),g,0,.13+.25*boom,0,beat)

def rim(at,g=1):
    t=clock(.32)
    x=.52*noise(t,1500,9000)*exp(-t*19)
    x+=sin(TAU*(t*202+.42*(1-exp(-t*92))))*exp(-t*24)
    x+=.41*sin(TAU*t*417)*exp(-t*48)+.18*noise(t,400,1600)*exp(-t*14)
    put(at,x*edges(t,.0007,.06),g,0,.67,.12,beat)
    for i,p in [(0,-.35),(.012,.37),(.019,-.61)]:
        put(at+i,noise(t,800,7600)*exp(-t*115)*edges(t,.001),.34*g,p,.25,0,beat)

def tick(at,g,p,d=.034,fr=2370,echo=.14):
    t=clock(d*5)
    x=noise(t,6400,14800)*.56+sin(TAU*t*fr)+.38*sin(TAU*t*fr*1.583)
    put(at,x*exp(-t/d)*edges(t,.0009,.016),g,p,.20,echo,beat)

def rush(at,g,d=1.2,tail=.45,lo=170,hi=7000,rev=1):
    t=clock(d+tail)
    rel=t-d
    for s in [-1,1]:
        a=rev*s*rel
        # Concentric layers lighten in colour near closest approach.
        x=1.3*noise(t,lo*.22,lo)*exp(-np.abs(rel)*1.9)
        x+=.61*noise(t,lo,mathmid(lo,hi))*exp(-np.abs(rel)*4.5)
        x+=.22*noise(t,mathmid(lo,hi),hi)*exp(-np.abs(rel)*8.4)
        x*=1-.44*np.tanh(a*5)
        put(at-d,x*edges(t,.78*d,.95*tail),g,s*.72,.4,0,foley)

def mathmid(a,b):
    return (a*b)**.5

def lock(at,g,p=0):
    # Servo, ceramic clack, spring rebound and damping.
    t=clock(.38)
    y=sin(TAU*(410*t+74*t*t+9*(1-exp(-9*t))))+.4*sin(TAU*829*t)
    put(at-.38,(y*.46+noise(t,1100,3600)*.18)*edges(t,.17,.025),g,p,.18,0,foley)
    for lag,ratio in [(0,1),(.036,.54),(.084,.18)]:
        x=sin(TAU*t*132)*exp(-t*23)
        for f in [437,962,2058,3710]:
            x+=.29*sin(TAU*f*t)*exp(-t*(28+.021*f))
        x+=noise(t,525,6100)*exp(-t*112)
        put(at+lag,x*edges(t,.0006),g*ratio,p,.32,.08,foley)

def arc(at,fr,to,d,g,p=0):
    t=clock(d)
    rate=np.log(to/fr)/d
    ph=TAU*fr*np.expm1(rate*t)/rate
    x=.76*sin(ph)+.21*sin(ph*2)+.1*sin(ph*3)
    put(at,x*edges(t,d*.44,d*.26),g,p,.53,.09,foley)

# Half-open extended voicings maintain a common upper fifth, A.
# Root (low), ensemble, rising arpeggio. MIDI pitch units, C4 = 60.
B=(35,[47,54,57,62,66],[59,62,66,69,73,74,78,81])  # Bm9
G=(31,[43,50,59,62,66],[55,62,66,69,71,74,78,81])  # Gmaj9
D=(26,[50,57,61,66,69],[57,62,66,69,73,74,78,81])  # Dmaj9
F=(30,[45,50,57,62,66],[57,62,66,69,74,76,78,81])  # D/F#
A=(33,[45,52,57,62,64],[57,62,64,69,71,74,76,81])  # Asus
C=(37,[45,52,57,61,64],[57,61,64,69,71,73,76,81])  # A/C#
E=(28,[47,52,55,62,66],[59,62,64,67,71,74,78,79])  # Em9

def harmony(at,ch,d,g,brass=0,choir=0,bass=1,attack=.24):
    root,notes,arp=ch
    if bass:
        foundation(at,root,d-.04,g*.84*bass)
    for j,n in enumerate(notes):
        p=[.14,-.28,.32,-.19,.02][j]
        sustained(at-.04,n,d,g*[.45,.52,.42,.38,.33][j],'silk',p,attack,.56)
        if brass and j<3:
            sustained(at-.02,n,d-.12,brass*g*.54,'horn',-p,.16,.36,.32)
        if choir and j>=2:
            sustained(at+.05,n+12,d,g*.24*choir,'vowel',-p,.38,.87,.66)

def cascade(at,ch,g,count=16,mode=0):
    patterns=[[0,2,4,3,1,5,3,2,0,2,6,3,2,4,3,2],
              [0,3,2,1,4,3,2,5,1,3,2,0,3,4,1,3],
              [0,1,2,3,4,2,5,3,1,2,3,5,3,6,4,2]]
    for i in range(count):
        n=ch[2][patterns[mode][i%16]]
        vol=g*[1,.42,.68,.5,.88,.42,.78,.46][i%8]*rnd(.88,1.1)
        glass(at+.125*i,n,vol,.5*sin(i*2),.083,.28,.22,1.19)

def strings(at,ch,g,run=False):
    for idx in ([0,2,3,4,6,8,10,11,12,14,15] if run else [0,3,6,8,11,14]):
        on = idx%4==0
        amp=g*(.95 if on else .59)
        n=ch[0]+12+(7 if idx in [3,11,15] else 0)
        chop(at+.125*idx,n,amp,-.33,.15 if on else .105)
        chop(at+.125*idx+.01,ch[1][(idx//2+1)%4],amp*.62,.40,.127)
        if on:
            chop(at+.125*idx-.005,ch[2][idx//4+1],amp*.38,.18,.21)

def drums(at,g,density=0):
    for i in [[0,6,11],[0,3,6,10,14],[0,4,7,8,12,14]][density]:
        kick(at+i/8,g*(1 if i%4==0 else .67))
    for i in [[8],[4,12],[4,12]][density]:
        rim(at+i/8,g*.38)
    for i in range(0,16,1 if density>0 else 2):
        tick(at+i/8,g*[.045,.029,.095,.035][i%4],rnd(-.55,.55),
             .042 if i%4==2 else .014,rnd(5400,8700),.09)

def melody(start,sequence,g=1,tau=.55):
    for offset,n,amp in sequence:
        glass(start+offset,n,amp*g,rnd(-.20,.20),tau,.69,.34,.69)

def film():
    # I  | Gravity. Deeply muted open fifths, followed by the ascent.
    harmony(.14,B,3.92,.163,choir=.48,bass=.64,attack=1.79)
    harmony(4,G,3.96,.243,brass=.34,choir=.64,attack=.96)
    melody(0,[(.85,66,.20),(2.5,73,.12),(3.25,74,.11),(5,69,.16),(6.5,71,.13)],tau=1.19)
    for s in [-1,1]:
        t=clock(8)
        rumble=.75*noise(t,27,112)+.27*noise(t,123,481)+.04*noise(t,460,4800)
        put(0,rumble*edges(t,1.2,1.3)*(.17+.83*ramp((t-3.53)/.8)),.165,.43*s,.21,0,foley)
    for i in [0,2,4,5,6,6.5,7,7.25,7.5,7.625,7.75,7.875]:
        kick(i,.16+.038*i,.5 if i in (0,4) else 0)
    rush(4,.21,1.0,1.9,215,6200)
    rush(8.01,.27,2.7,.6,241,14930)
    arc(3.77,52,780,4.32,.10,-.27)
    arc(5.12,66,1175,2.95,.053,.44)

    # II | Breach the cloud deck. Introduce the five-note signature,
    #      leaving half a bar of space either side of the name.
    for j,ch in enumerate([D,C,B,G]):
        at=8+j*2
        harmony(at,ch,1.96,.36,.76,.83)
        strings(at,ch,.154)
        kick(at,.87,1 if j in (0,2) else .38)
        kick(at+.75,.4)
        rim(at+1,.29)
        if j<3:
            cascade(at,ch,.129,16,1)
        else:
            cascade(at,ch,.129,10,2)
    melody(8,[(0,69,.34),(.75,73,.26),(1.5,74,.28),(2,76,.34),(3.5,73,.21),
             (4,78,.32),(5.25,74,.23),(6,71,.34),(6.75,69,.17)],tau=.61)
    rush(8,.21,.39,1.85,507,14930)
    rush(10.42,.145,.92,.74,420,11100,-1)
    rush(12,.193,1,.76,187,4500)
    rush(14,.165,.71,.62,170,11020,-1)
    rush(15.98,.233,1.48,.58,295,12000)
    kick(16,1.11,1)
    harmony(16,D,1.45,.35,.93,1)
    glass(16,74,.33,0,1.02,.64,.21,.65)
    glass(16.02,81,.10,-.21,.58,.71,.21,.58)

    # III | Machine choreography. Answer each actuator with a tuned harmonic.
    for j,ch in enumerate([B,B,G,G,F,A,E]):
        at=18+j*2
        harmony(at,ch,1.86,.21,bass=.45)
        drums(at,.79 if j<4 else .86,0 if j<2 else 1)
        for k in [0,3,6,8,11,14]:
            t=at+k*.125
            foundation(t,ch[0]+(12 if k in (6,14) else 0),.09 if k%4 else .174,.35,1)
            if k%4:
                chop(t,ch[2][(k+j)%4],.095,.3)
        cascade(at,ch,.137 if j<3 else .121,16,j%3)
    for i in range(15):
        # Braided filaments count into the next cut.
        tick(18+i*.15-.003*i*i,.089,-.76+.10*i,.012,1400+230*i,.29)
    for tm in [18,20,22,24,26,29,31.95]:
        rush(tm,.15 if tm<31 else .24,.54 if tm<31 else 1.74,.38,330,9200)
    for tm,g,p in [(22,.31,0),(22.5,.27,-.55),(22.875,.24,.55),(23.5,.29,-.3),
                   (24.0,.35,.32),(24.75,.21,.5),(25.5,.36,0)]:
        lock(tm,g,p)
    for s in [-1,1]:
        t=clock(3.47)
        water=noise(t,150,680)+.39*noise(t,1650,7200)
        put(25.83,water*edges(t,.43,1.28)*(.61+.27*sin(t*5+s)),.115,s*.74,.3,0,foley)
    melody(26,[(0,66,.26),(.75,69,.18),(1.5,74,.25),(3,76,.27),(4,78,.21),(4.75,74,.16)])
    kick(29,.72,.66)
    arc(28.66,587,74,.88,.19,.25)
    arc(30.23,82,1320,1.87,.13,-.29)

    # IV | Data. Sixteenths form a ratchet, the last number locks on a beat.
    for j,ch in enumerate([B,G,D,A,B,G,A]):
        at=32+2*j
        harmony(at,ch,1.83,.282,.49,.42)
        drums(at,.885,1 if j<4 else 2)
        strings(at,ch,.142,j>1)
        cascade(at,ch,.121,16,(j+1)%3)
    melody(32,[(0,78,.23),(1.5,74,.19),(2.75,71,.22),(3,69,.13),(4,74,.31),
              (6,76,.23),(7,73,.25),(8,74,.29),(8.75,73,.14),(10,71,.26),
              (10.75,74,.19),(12,76,.21)])
    for at,span in [(32,2.0),(36,.5),(39,.75)]:
        ticks = 31 if span > 1 else 17
        for i in range(ticks):
            f=i/ticks
            tick(at+span*(.57*f+.43*f**3),.069,.5-f,.008,1050+2800*f,.04)
        lock(at+span,.31 if at==32 else .23)
        glass(at+span,81,.095,.16,.19,.49,.16,1.15,foley)
        rush(at,.19,.62,.38,197,8000)
    arc(38.81,116,1175,.76,.14,.47)
    for i in range(4):
        rush(42+.74*i,.13,.41,.32,386,12000,1-2*(i%2))
        glass(42+.75*i,[71,74,76,81][i],.105,-.6+.36*i,.17,.43,.46,1.41,foley)
    rush(45.91,.225,1.24,.48,215,9600)

    # V | Passenger. Open out the stereo field and remove the pulse.
    harmony(46,F,3.87,.19,choir=.71,bass=.64,attack=.57)
    lock(46,.125,0)
    for at,n,g,p in [(46,74,.26,-.21),(46.125,81,.16,.21),(48,73,.17,-.25),(48.25,78,.19,.21)]:
        glass(at,n,g,p,.45,.49,.09,.65,foley)
    rush(50.02,.14,1.46,1.35,134,4500)
    harmony(50,G,3.93,.26,.19,1.15,.69,.89)
    harmony(54,B,1.97,.291,.39,1.18,.83,.43)
    harmony(56,D,1.96,.31,.55,1.18,.93,.43)
    harmony(58,A,1.89,.33,.66,1.15,.95,.31)
    melody(50,[(0,69,.24),(.75,71,.15),(1.5,74,.21),(3,78,.16),(4,73,.28),(5.5,74,.21),
               (6,69,.29),(6.75,73,.21),(7.5,74,.26),(8,76,.29)],tau=.9)
    for s in [-1,1]:
        t=clock(10)
        x=noise(t,42,139)+.26*noise(t,380,1084)+.04*noise(t,2700,7300)
        put(46,x*edges(t,.41,1.92),.048,s*.46,.09,0,foley)
    for i in range(6):
        kick(54+i,.22+i*.075,.56)
    for i,ch in enumerate([D,A]):
        strings(56+i*2,ch,.124+.04*i,i>0)
        cascade(56+i*2,ch,.102+.04*i,16,2)
    for i in range(12):
        rim(58.5+i*.125,.037+.022*i)
    rush(56,.155,1.42,.8,196,4900)
    rush(60,.36,3.31,1.73,235,14000)
    arc(57.5,73.42,734,2.54,.113)

    # VI | All systems. Long brass line, string motor and upper octave answer.
    for j,ch in enumerate([G,A,B,F,G]):
        at=60+2*j
        harmony(at,ch,1.96,.43,1,1.16)
        strings(at,ch,.208,True)
        if j<4:
            drums(at,.96,2)
            cascade(at,ch,.153,16,2 if j%2==0 else 0)
        else:
            kick(at,1.27,1)
            cascade(at,ch,.139,12,2)
        if j:
            rush(at,.20 if j<4 else .3,.84,.82,285,12800,1-2*(j%2))
        for p in (-.79,.79):
            t=clock(1.8)
            shimmer=noise(t,3950,14100)+.33*noise(t,1400,6700)
            put(at,shimmer*exp(-2.5*t)*edges(t,.013,.19),.092,p,.34,0,beat)
    for at,n,d in [(60,62,.74),(60.75,66,.69),(61.5,67,.44),(62,69,1.44),(63.5,64,.46),
                  (64,66,1.39),(65.5,69,.46),(66,74,1.69),(68,71,1.96)]:
        sustained(at,n,d,.21,'horn',-.19,.13,.35,.51)
        sustained(at,n+12,d,.127,'silk',.15,.2,.45,.57)
        glass(at,n+12,.24,.03,.58,.49,.13,.87)
    rush(69.95,.22,1.13,.17,332,15300)
    arc(68.07,98,880,1.97,.113,-.17)

def flare(at,n,d,g):
    # Split horn section. Pressure controls the spectral bloom, while each
    # player's note starts slightly flat and bends up to concert pitch.
    for i in range(4):
        t=clock(d+.62)
        f=hz(n+12*(i%2))
        env=edges(t,.14+i*.023,.64)
        phase=(t*(1+rnd(-.0045,.0045))-.0032*(1-exp(-t*9))
             +.000063*sin(2*pi*t*rnd(4.4,5.1)))*TAU*f+rnd(0,TAU)
        bright=(.22+.78*ramp(t/.59))*ramp((t[-1]-t)/.88)
        tone=sin(phase)+.54*sin(phase*2)
        tone+=bright*(.38*sin(phase*3)+.21*sin(phase*4)+.18*sin(phase*5))
        tone=np.tanh(tone*(.9+.86*bright))
        put(at+.018*i,tone*env,g*(.74 if i%2 else 1),[-.56,.48,.60,-.44][i],.38)

def details():
    # The outer register is empty early on. A thin, bowed harmonic follows
    # the first rising light and carries across the first cut.
    for at,n,d,g in [(.34,78,3.69,.042),(3.65,81,4.45,.055),
                     (7.24,86,2.37,.06),(14.35,81,1.59,.063)]:
        sustained(at,n,d,g,'silk',-.16,.91,.86,.72)
    for at,n,d,g in [(8,50,1.39,.103),(12,47,1.42,.103),(16,50,1.14,.125),
                     (56,50,1.52,.086),(58,45,1.46,.117),(60,43,1.38,.159),
                     (62,45,1.44,.159),(64,47,1.51,.163),(66,50,1.61,.167),
                     (68,55,1.97,.168)]:
        flare(at,n,d,g)
    # Downbeat of each large scene stirs the distant air. Use a reverse
    # swell into the climax and a sharp cut only on the final release.
    for at,g in [(8,.067),(16,.073),(32,.058),(56,.062),(60,.071),(68,.063)]:
        t=clock(1.9)
        for s in [-1,1]:
            x=noise(t,2400,11300)*exp(-2.01*t)+.54*noise(t,8200,15000)*exp(-1.4*t)
            put(at,x*edges(t,.012,.45),g,s*.76,.49,0,foley)
    # Tiny individual strands pass the lens in a stream of ceramic grains.
    for k in range(93):
        p=rnd(-.92,.92)
        n=rng.choice([71,74,78,81,85,86])
        fr=hz(n)*rng.choice([2,3,4])
        t=clock(.088)
        x=sin(TAU*t*fr)+.32*noise(t,5470,13100)
        onset=rnd(0,3.55)
        put(18.16+onset,x*edges(t,.0008,.031)*exp(-t*rnd(52,165)),
            .052*(.56+.44*sin(onset*4.19)),p,.62,.41,foley)
    # Counter-rotating motors under the dry latches.
    for i in range(2):
        t=clock(3.96)
        rotor=(t+.037*sin(2*pi*.63*t+.17*i))*(165+1.8*i)
        x=.62*sin(2*pi*rotor)+.38*sin(4*pi*rotor)+.23*sin(10*pi*rotor)
        x+=.39*noise(t,460,2350)
        put(21.95,x*edges(t,.4,.47)*(.62+.38*sin(2*pi*1.33*t+i)),.133,
            [-.68,.68][i],.33,0,foley)
    # Alternating, clocked relay pairs mark the path comparisons.
    for k in range(8):
        t=clock(.17)
        x=sin(TAU*t*1175*(1+(k%2)*.5))*.38+noise(t,3100,7100)*.27
        put(42+.4375*k,x*exp(-t*53)*edges(t,.001),
            .135,(-1)**k*.64,.44,.48,foley)
    # Pressure change on moving inside: slowly evolving fluted resonances.
    for n in (74,78,81):
        t=clock(6.67)
        f=hz(n)
        x=noise(t,f-14,f+14)*.52+noise(t,f*2-32,f*2+32)*.21
        put(49.6,x*edges(t,1.61,1.93)*(.68+.31*sin(t*2.31+n)),.057,
            rnd(-.73,.73),.53,0,foley)

def phrasing():
    # Let the short electronic counts sit in their own space for half a beat.
    # These moves happen before echoes, preserving the tail of the preceding bar.
    for at,d,depth in [(8,.22,.36),(16,.44,.52),(18,.29,.35),(22,.21,.24),
                       (32,.36,.52),(36,.23,.57),(39,.37,.62),(42,.25,.4),
                       (46,.55,.65),(60,.24,.51)]:
        i,j=round(SR*(at-d)),round(SR*at)
        t=clock(d)
        env=1-depth*ramp(t/(.34*d))*ramp((d-t)/.028)
        for bus in (music,beat):
            bus[i:j]*=env[:,None]
    for off,g,n in [(.0,.17,81),(.36,.112,78),(.95,.078,74)]:
        glass(50+off,n,g,.6-off,.69,.54,.38,.54,foley)
    # The cabin is cool, quiet and spacious. Short distant overtones pass
    # from side to side as the view clears.
    for i in range(6):
        t=clock(1.28)
        n=[86,81,78,83,85,86][i]
        f=hz(n)
        x=sin(TAU*(f*t+.091*sin(20*t)))+.34*sin(2.008*TAU*f*t)
        put(50.14+.9*i,x*edges(t,.36,.8),.036,(-1)**i*.8,.91,.36,foley)

def identity():
    # A single rising three-tone mnemonic after one second of vacuum.
    harmony(71,D,2.32,.207,.26,.74,.86,.51)
    kick(71,.43,.88)
    for at,n,g,p in [(71,69,.235,-.17),(71.25,73,.191,.14),(71.5,74,.27,0),
                     (71.506,81,.087,.21),(71.51,62,.17,-.14)]:
        glass(at,n,g,p,.86,.68,.18,.61)
    rush(71.48,.071,.57,1.85,326,9300)

def hall():
    # A damped asymmetric chamber. The reflected signal has no sub-bass.
    for lag,amount in [(.375,.61),(.75,.31),(1.125,.17),(1.5,.08)]:
        n=round(lag*SR)
        x=filt(echoes[:-n,::-1 if lag in (.375,1.125) else 1],[340,5100],'bandpass')
        music[n:]+=amount*x
        room[n:]+=.55*amount*x
    t=clock(3.6)
    room[:]=filt(room,[185,8300],'bandpass')
    for i in range(2):
        x=room[:,i]*.84+room[:,1-i]*.34
        impulse=(noise(t,150,3700)*exp(-2.01*t)+.56*noise(t,3600,10900)*exp(-4.32*t))
        impulse*=ramp((t-.026)/.062)*ramp((t[-1]-t)/.3)
        impulse*=.36/np.sqrt(np.sum(impulse**2))
        for time,level in [(.024,.19),(.043,-.22),(.060,-.14),(.083,.09),(.125,.06)]:
            impulse[int(SR*(time+rnd(-.004,.004)))]=level
        music[:,i]+=signal.oaconvolve(x,impulse)[:len(music)]

def master():
    # Feed-forward stereo linked bus compression and lookahead peak limiting.
    beat[:]=filt(beat,29,'highpass')
    music[:]=filt(music,29,'highpass')
    foley[:]=filt(foley,29,'highpass')
    b=beat.reshape(-1,96,2)
    level=np.sqrt(np.mean(b*b,axis=(1,2)))
    sidechain=signal.lfilter([.034],[1,-.966],np.maximum(level-.08,0.))
    sidechain=np.clip(1.-sidechain*1.15,.76,1)
    music[:]*=np.repeat(sidechain,96)[:,None]
    mix=music+beat+foley
    # Clear low mid build-up, restore air.
    mix-=filt(mix,[141,640],'bandpass',1)*.23
    mix+=filt(mix,1780,'highpass',1)*.28
    # Preserve mono low end and enhance interchannel details above 300 Hz.
    side=filt((mix[:,0]-mix[:,1])*.5,300,'highpass',1)
    mix[:,0]+=.17*side
    mix[:,1]-=.17*side
    mix=filt(mix,23,'highpass')
    mix[70*SR:71*SR]=0
    mix[70*SR-960:70*SR]*=ramp(clock(.02)[::-1]/.02)[:,None]
    mix[71*SR:71*SR+960]*=ramp(clock(.02)/.02)[:,None]
    mix[-2*SR:]*=ramp(clock(2)[::-1]/2)[:,None]
    level=np.sqrt(ndimage.uniform_filter1d(np.mean(mix**2,axis=1),size=4300))
    avg=signal.lfilter([1/3900],[1,-1+1/3900],level)
    gain=.69*np.maximum(1,avg/.18)**(-.46)
    mix*=gain[:,None]
    peak=ndimage.maximum_filter1d(np.max(np.abs(mix),axis=1),1440)
    lim=ndimage.uniform_filter1d(np.minimum(1,.804/(peak+1.e-6)),740)
    mix*=lim[:,None]
    for i in range(0,END,2):
        xx=mix[i*SR:(i+2)*SR]
        power=20*np.log10(np.sqrt(np.mean(xx*xx))+1.e-8)
        print('%02d  %5.1f dB   %.3f pk   %.2f corr   %.1f reduction'%(i,power,
            np.max(np.abs(xx)),np.corrcoef(xx.T)[0,1],-20*np.log10(min(lim[i*SR:(i+2)*SR]))))
    return mix

def render():
    film()
    details()
    phrasing()
    for bus in (music,beat,foley,room,echoes):
        bus[70*SR:]=0
    identity()
    hall()
    mix=master()
    out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('master.wav')
    write(str(out),SR,np.round(32767*mix).astype('<i2'))

if __name__=='__main__':
    render()
