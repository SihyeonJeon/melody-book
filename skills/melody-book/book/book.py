#!/usr/bin/env python3
"""The book: what 8-bar sung sections of known songs do, and where. Python 3 standard library only.

  book.py kinds                                   what is in the book, and how many songs
  book.py cards --kind KIND                       the cards, with their rates for that kind and for the stock agent
  book.py plan  --kind KIND [--n 3] [--seed 1]    layouts of songs drawn at random from that kind
  book.py plan  --id ID                           one layout
  book.py check melody.mid [--plan ID] [--key C] [--chords "F | G | Am Em | ..."] [--bar1 0]
                                                  which cards and which items of the plan are found in a melody

Beats are quarter notes, 4 to a bar. --bar1 says how many beats of the file come before bar 1 (4 when the file has a free bar for notes that start early).
--chords gives one entry per bar between | signs; chords inside a bar share it equally. Cards that need the key or the chords say so when they are missing."""
import sys,os,json,random,math,argparse,collections
HERE=os.path.dirname(os.path.abspath(__file__));L=4
DEG=[0,0,1,1,2,3,3,4,4,5,5,6]
QUAL={'maj':(0,4,7),'min':(0,3,7),'dim':(0,3,6),'aug':(0,4,8),'sus4':(0,5,7),'sus2':(0,2,7),'5':(0,7)}
g=lambda t:math.floor(t*2+.5)
mean=lambda v:sum(v)/len(v)
def avg(v):
    v=[x for x in v if x is not None];return mean(v) if v else None
class Section:
    """notes [(start, pitch)] in beats from bar 1 (negative = before it); chords [(start, end, root 0-11, quality)]; key (tonic 0-11, 'maj' or 'min')"""
    def __init__(s,notes,bars=8,chords=(),key=None):
        s.bars=bars;s.ch=chords;s.key=key;f=0 if key is None else key[0] if key[1]=='maj' else (key[0]+3)%12
        s.n=[(t,p,7*((p-f)//12)+DEG[(p-f)%12]) for t,p in notes];s.home=0 if key is None or key[1]=='maj' else 5
        w=[b[0]-a[0] for a,b in zip(s.n,s.n[1:])];st=[]
        for i,x in enumerate(w):                 # a stop: 1.5 beats or more to the next note, and twice the usual wait around it
            if x>=1.5-1e-6:
                z=sorted(w[max(0,i-6):i]+w[i+1:i+7]);m=z[len(z)//2] if z else 0
                if x>=2*m-1e-6:st.append(i)
        e=[0]+[i+1 for i in st]+[len(s.n)];s.lines=list(zip(e,e[1:]))
        s.B=[[x for x in s.n if (b*L if b else -L)-1e-6<=x[0]<(b+1)*L-1e-6] for b in range(bars)]
    def like(s,a,b,pitch=False):
        k=lambda c:{(g(x[0]-c*L),x[2]) if pitch else g(x[0]-c*L) for x in s.B[c]}
        x,y=k(a),k(b);return len(x&y)/max(len(x),len(y)) if x and y else None
    def on(s,i):
        for a,b,r,q in s.ch:
            if a<=s.n[i][0]+1e-6<b:return (s.n[i][1]-r)%12 in QUAL.get(q,(0,4,7))
# ---- one test per card: True, False, or None when the question does not arise
def middle_stop(s):
    m=s.bars*L/2;return any(m-1-1e-6<=s.n[a][0]<=m+2+1e-6 for a,b in s.lines[1:])
def stop_every_second_bar(s):
    t=[s.n[a][0] for a,b in s.lines[1:]];return mean([any(x-1-1e-6<=y<=x+2+1e-6 for y in t) for x in range(2*L,s.bars*L,2*L)])>.5
def last_bar_open(s):return len(s.B[-1])<=mean([len(b) for b in s.B[:-1]])/3
def starts_before_the_bar(s):return s.n[0][0]<-1e-6
def starts_inside_the_bar(s):return mean([.25-1e-6<=s.n[a][0]%L<L-1-1e-6 for a,b in s.lines])>.5
def knock(s):
    v=[s.n[a][1]==s.n[a+1][1] for a,b in s.lines if b-a>=3];return mean(v)>=.5 if v else None
def same_start_new_ending(s):
    h=s.bars//2;a,z=s.like(0,h,True),s.like(h-1,s.bars-1,True);return None if a is None else a>=.75 and (z is None or z<.5)
def copied_rhythm(s):
    h=s.bars//2;r=avg([s.like(b,b+h) for b in range(h)]);p=avg([s.like(b,b+h,True) for b in range(h)]);return None if r is None else r>=.75 and p<.5
def open_then_closed(s):
    a=[x for x in s.n if x[0]<s.bars*L/2-1e-6];return None if not a or len(a)==len(s.n) else (a[-1][2]-s.home)%7!=0 and (s.n[-1][2]-s.home)%7==0
def arch(s):
    v=[max(p)>p[0] and max(p)>p[-1] for p in([x[1] for x in s.n[a:b]] for a,b in s.lines if b-a>=4)];return mean(v)>.5 if v else None
def lean(s):
    v=[]
    for a,b in s.lines:
        if b-a<3:continue
        o,p=s.on(b-2),s.on(b-1)
        if o is not None and p is not None:v.append((not o) and p and 0<abs(s.n[b-1][1]-s.n[b-2][1])<=2)
    return any(v) if v else None
def three_together(s):
    l=lean(s);return None if l is None else middle_stop(s) and last_bar_open(s) and l
# ---- the note cards
def inner(s):return [(i-1,i) for a,b in s.lines for i in range(a+1,b)]
def line_notes(s,a,b):
    """one line: how much of it stays on the same pitch, its jumps, and whether its last note is in the chord"""
    p=[x[1] for x in s.n[a:b]];d=[y-x for x,y in zip(p,p[1:])];z=sum(q==0 for q in d);u=any(q>=5 for q in d);v=any(q<=-5 for q in d);e=s.on(b-1)
    return ['one note' if not d else 'none' if not z else 'some' if z<len(d)/3-1e-9 else 'many','up and down' if u and v else 'up' if u else 'down' if v else 'none',None if e is None else 'in the chord' if e else 'outside the chord']
def main_pitch(s):return max(collections.Counter(x[1] for x in s.n).values())/len(s.n)
def off_beat(s):return sum(abs(x[0]-round(x[0]))>=.1 for x in s.n)/len(s.n)
def between(s,i):return abs(s.n[i][0]-round(s.n[i][0]))>=.1
def jumps(s):return [j for i,j in inner(s) if abs(s.n[j][1]-s.n[i][1])>=5]
def same_pitch_again(s):
    v=[s.n[i][1]==s.n[j][1] for i,j in inner(s)];return sum(v)>=len(v)/8 if v else None
def same_pitch_between(s):return any(s.n[i][1]==s.n[j][1] and between(s,j) for i,j in inner(s))
def outside_again(s):
    v=[s.n[i][1]==s.n[j][1] for i,j in inner(s) if s.on(i) is False];return any(v) if v else None
def one_pitch_returns(s):return main_pitch(s)>=.25
def between_beats(s):return off_beat(s)>=1/3
def jump_lands_between(s):
    v=[between(s,j) for j in jumps(s)];return any(v) if v else None
def jump_goes_on(s):
    m=dict(inner(s));v=[(s.n[j][1]-s.n[j-1][1])*(s.n[j+1][1]-s.n[j][1])>0 for j in jumps(s) if j in m];return any(v) if v else None
def four_in_a_row(s):
    r=m=1;p=0
    for i,j in inner(s):
        d=s.n[j][2]-s.n[i][2]
        if i in {a for a,b in s.lines}:r,p=1,0
        r=r+1 if abs(d)==1 and d==p else 2 if abs(d)==1 else 1;p=d;m=max(m,r)
    return m>=4
TESTS=dict(same_pitch_again=same_pitch_again,same_pitch_between=same_pitch_between,outside_again=outside_again,one_pitch_returns=one_pitch_returns,between_beats=between_beats,jump_lands_between=jump_lands_between,jump_goes_on=jump_goes_on,four_in_a_row=four_in_a_row,middle_stop=middle_stop,stop_every_second_bar=stop_every_second_bar,last_bar_open=last_bar_open,starts_inside_the_bar=starts_inside_the_bar,starts_before_the_bar=starts_before_the_bar,knock=knock,same_start_new_ending=same_start_new_ending,copied_rhythm=copied_rhythm,open_then_closed=open_then_closed,arch=arch,lean=lean,three_together=three_together)
# ---- the layout of one section: places only
def at(t):t=g(t)/2;return [int(t//L)+1,t%L+1]
def last_bar(s):
    n=len(s.B[-1]);return 'no note' if n==0 else 'one or two notes' if n<=2 else 'open' if last_bar_open(s) else 'sung'
def returns(s):
    o=[]
    for b in range(1,s.bars):
        p=[a for a in range(b) if (s.like(a,b,True) or 0)>=.75];r=[a for a in range(b) if (s.like(a,b) or 0)>=.75]
        if p:o.append([b+1,p[0]+1,'places and pitches'])
        elif r:o.append([b+1,r[0]+1,'places only'])
    return o
def top(s):
    t=max(x[1] for x in s.n);i=next(k for k,x in enumerate(s.n) if x[1]==t);d=s.n[i][1]-s.n[i-1][1] if i else 0
    return dict(at=at(s.n[i][0]),reached='it opens a line' if i in {a for a,b in s.lines} else 'by a jump up of 5 semitones or more' if d>=5 else 'by a smaller move up',times=sum(x[1]==t for x in s.n))
def beat(t):t=math.floor(t+1e-6);return [t//L+1,t%L+1]
def layout(s):return dict(lines=[[at(s.n[a][0]),max(at(s.n[a][0]),beat(s.n[b-1][0]))] for a,b in s.lines],returns=returns(s),top=top(s),last_bar=last_bar(s))   # starts to the half beat, last notes to the beat, no note counts
# ---- figures about the notes, no order and no pitch names
def moves(s):
    """(how many, out of how many): changes of pitch inside lines that go one scale step, and a fourth or more; notes outside the chord that go on one scale step away, among those that go on to another scale step"""
    c=[(i,abs(s.n[j][2]-s.n[i][2])) for i,j in inner(s) if s.n[i][1]!=s.n[j][1]];o=[d for i,d in c if d and s.on(i) is False]
    return dict(step=(sum(d==1 for _,d in c),len(c)),far=(sum(d>=3 for _,d in c),len(c)),out=(sum(d==1 for d in o),len(o)))
LEAST=dict(step=8,far=8,out=4)   # a section with fewer such moves gets no figure
def tenths(s):
    m=moves(s)
    if sum(s.on(i) is not None for i in range(len(s.n)))<.8*len(s.n):m['out']=(0,0)
    return {k:round(a/n*10) if n>=LEAST[k] else None for k,(a,n) in m.items()}
def notes_of(s):return dict(per_line=[line_notes(s,a,b) for a,b in s.lines],pitches=len({x[1] for x in s.n}),main=round(main_pitch(s)*10),off=round(off_beat(s)*10),**tenths(s))
PARTS=['again', 'main', 'off', 'step', 'far', 'out']
WORD=dict(again={'one note':'a single note','none':'never stays on a pitch','some':'stays on a pitch in under a third of its moves','many':'stays on a pitch in a third of its moves or more'},leap={'none':'no jump of 5 semitones or more','up':'jumps up, never down','down':'jumps down, never up','up and down':'jumps up and down'})
def line_words(q):
    o=[] if q[0]!='one note' else [WORD['again'][q[0]]]
    if q[0]!='one note':o=[WORD[k][v] for k,v in (('again',q[0]),('leap',q[1])) if k in PARTS]
    return o+(['last note '+q[2]] if 'end' in PARTS and q[2] else [])
def whole(p):
    o=[]
    if 'off' in PARTS:o.append(('off',f'about {p["off"]} in 10 notes fall between two beats'))
    if 'main' in PARTS:o.append(('main',f'the most used pitch takes about {p["main"]} in 10 notes'))
    if 'pitches' in PARTS:o.append(('pitches',f'{p["pitches"]} different pitches'))
    return o
def moving(p):
    q=lambda v:'at most 1 in 20' if v==0 else 'at least 19 in 20' if v==10 else f'about {v} in 10'
    return [(k,w) for k,w in (('step',f'{q(p["step"])} changes of pitch go one scale step'),('far',f'{q(p["far"])} changes of pitch go a fourth or more'),('out',f'{q(p["out"])} notes outside the chord that move to another pitch go one scale step')) if p[k] is not None]
# ---- reading a file
def midi(path):
    d=open(path,'rb').read()
    if d[:4]!=b'MThd':sys.exit('not a MIDI file: '+path)
    tpb=int.from_bytes(d[12:14],'big');i=8+int.from_bytes(d[4:8],'big');N={}
    while i+8<=len(d):
        end=i+8+int.from_bytes(d[i+4:i+8],'big');ok=d[i:i+4]==b'MTrk';i+=8;t=0;st=None
        while ok and i<end:
            v=0
            while True:
                c=d[i];i+=1;v=v<<7|c&127
                if c<128:break
            t+=v;c=d[i]
            if c>=128:
                i+=1
                if c<240:st=c
            else:
                if st is None:sys.exit('broken MIDI file: '+path)
                c=st
            if c in(255,240,247):
                if c==255:i+=1
                v=0
                while True:
                    x=d[i];i+=1;v=v<<7|x&127
                    if x<128:break
                i+=v
            elif c>>4 in(12,13):i+=1
            else:
                if c>>4==9 and d[i+1]:N[t/tpb]=max(N.get(t/tpb,0),d[i])
                i+=2
        i=end
    return sorted(N.items())
def pc(n):return ({'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}[n[0].upper()]+n[1:].count('#')+n[1:].count('♯')-n[1:].count('b')-n[1:].count('♭'))%12
def chords(text):
    o=[]
    for b,x in enumerate(text.strip().strip('|').split('|')):
        c=x.split()
        for i,n in enumerate(c):
            n=n.split('/')[0];k=2 if n[1:2] in('#','b','♯','♭') else 1;q=n[k:]
            q='sus4' if 'sus4' in q or q.endswith('sus') else 'sus2' if 'sus2' in q else 'dim' if q.startswith(('dim','°','o','m7b5','ø')) else 'aug' if q.startswith(('aug','+')) else 'min' if q.startswith(('m','-')) and not q.startswith('maj') else '5' if q=='5' else 'maj'
            o.append((b*L+i*L/len(c),b*L+(i+1)*L/len(c),pc(n[:k]),q))
    return o
def key(t):
    t=t.strip();k=2 if t[1:2] in('#','b','♯','♭') else 1;r=t[k:].strip().lower();return pc(t[:k]),'min' if r.startswith('m') and not r.startswith('maj') else 'maj'
# ---- printing
load=lambda n:json.load(open(os.path.join(HERE,n),encoding='utf8'))
pct=lambda x:f'{x:.0%}'
pl=lambda p:f'bar {p[0]} beat {p[1]:g}' if p[0]>0 else f'beat {p[1]:g} of the bar before bar 1'
def kinds():
    K=load('kinds.json');print(K['what'])
    for k in K['kinds']:print(f'{k["kind"]:20s} {k["songs"]:4d} songs  {k["what"]}')
    for c in K['credits']:print(c)
def cards(kind):
    C=load('cards.json')
    if kind not in C['kinds']:sys.exit('no such kind; see book.py kinds')
    print(f'Rates: share of songs whose 8-bar section shows it. Kind: {kind}. Stock agent: {C["stock"]}.\n{C["note"]}')
    for G in C['findings']:
        print(f'\n## {G["name"]}'+('\n'+G['text'] if G['text'] else ''))
        for c in G['cards']:
            r=c['rates'].get(kind);print(f'\n- {c["name"]} [{c["id"]}]\n  {c["what"]}\n  {kind}: '+(f'{pct(r[0])} of {r[1]} songs' if r else 'not measured (this corpus has no chords)' if c['needs']=='chords' and kind.startswith('cantopop') else 'not measured (under 10 songs)')+f'. Stock agent: {pct(c["stock"][0])} of {c["stock"][1]} melodies.\n  {c["gap"]}\n  {c["place"]}\n  {c["where"]}\n  Layout: {c["example"]}')
def show(p):
    print(f'\n{p["id"]}\n  {p["section"]}, 8 bars of 4. {p["list"]}.')
    for i,(a,b) in enumerate(p['lines']):print(f'  line {i+1}: starts at {pl(a)}, last note at {pl(b)}'+''.join('; '+w for w in line_words(p['notes']['per_line'][i])))
    for b,a,h in p['returns']:print(f'  bar {b} brings back bar {a}: {h}')
    if not p['returns']:print('  no bar comes back')
    print(f'  highest note: first at {pl(p["top"]["at"])}, reached {p["top"]["reached"]}'.replace('reached it opens','it opens')+f', sung {p["top"]["times"]} time'+'s'*(p["top"]["times"]>1)+f'\n  last bar: {p["last_bar"]}'+''.join('\n  '+w for _,w in whole(p['notes'])+moving(p['notes']))+f'\n  {p["credit"]}')
def both_halves(p):
    """does a line of the layout reach bars 1 to 4, and one bars 5 to 8? Two of the 627 leave a half empty; a draw passes them over and takes the next"""
    return any(z[0]>=5 for a,z in p['lines']) and any(a[0]<=4 for a,z in p['lines'])
def plan(kind,n,seed,id_):
    P=load('plans.json')['plans']
    if id_:Q=[p for p in P if p['id']==id_]
    else:
        Q=[p for p in P if kind in p['kinds']]
        if Q:Q=[p for p in random.Random(seed).sample(Q,min(n+2,len(Q))) if both_halves(p)][:n]
    if not Q:sys.exit('nothing there; see book.py kinds')
    for p in Q:show(p)
def check(path,pid,k,ch,bar1):
    n=[(t-bar1,p) for t,p in midi(path)];C=load('cards.json');late=[x for x in n if x[0]>=8*L];n=[x for x in n if -L<=x[0]<8*L]
    if len(n)<6:sys.exit('under 6 notes in the 8 bars')
    key_given=k;s=Section(n,8,chords(ch) if ch else (),key(k) if k else None);print(f'{len(n)} notes, {len(s.lines)} line'+'s'*(len(s.lines)>1)+(f'; {len(late)} notes after bar 8 left out' if late else ''))
    print('\nCards')
    for G in C['findings']:
        for c in G['cards']:
            r='not checked, give --chords' if c['needs']=='chords' and not ch else 'not checked, give --key' if c['needs']=='key' and not k else {True:'found',False:'not found',None:'does not arise'}[TESTS[c['id']](s)];print(f'  {c["name"]}: {r}')
    if pid:
        p=next((p for p in load('plans.json')['plans'] if p['id']==pid),None)
        if not p:sys.exit('no such plan')
        y=layout(s);f=lambda ok:'found' if ok else 'not found';b=lambda q:(q[0]-1)*L+q[1]-1;print(f'\nPlan {pid} (lines within half a beat at the start, a beat at the end; a jump is 5 semitones or more)\n  lines: {len(p["lines"])} in the plan, {len(y["lines"])} in the melody')
        for i,(a,z) in enumerate(p['lines']):
            m=[q for q in y['lines'] if abs(b(q[0])-b(a))<=.5];print(f'  line {i+1} starts at {pl(a)}: {f(m)}; ends at {pl(z)}: {f(any(abs(b(q[1])-b(z))<=1 for q in m or y["lines"]))}')
            u=y['lines'].index(m[0]) if m else None;q=p['notes']['per_line'][i];h=notes_of(s)['per_line'][u] if m else [None]*3
            for k,j in(('again',0),('leap',1),('end',2)):
                if k in PARTS and q[j] and q[0]!='one note' and (k!='end' or ch):print(f'    {WORD[k][q[j]] if k in WORD else "last note "+q[j]}: {f(h[j]==q[j])}')
        for r in p['returns']:
            v=s.like(r[1]-1,r[0]-1,r[2]=='places and pitches');print(f'  bar {r[0]} brings back bar {r[1]}, {r[2]}: {f((v or 0)>=.75)}')
        x=[r for r in y['returns'] if r[0] not in [q[0] for q in p['returns']]]
        if x:print('  returns the plan does not have: '+', '.join(f'bar {r[0]} of bar {r[1]} ({r[2]})' for r in x))
        print(f'  highest note first in bar {p["top"]["at"][0]}: {f(y["top"]["at"][0]==p["top"]["at"][0])}\n  highest note, {p["top"]["reached"]}: {f(y["top"]["reached"]==p["top"]["reached"])}\n  last bar, {p["last_bar"]}: {f(y["last_bar"]==p["last_bar"])}')
        h=notes_of(s)
        for k,w in whole(p['notes']):print(f'  {w} (within 1): {f(abs(h[k]-p["notes"][k])<=1)}')
        m=moves(s)
        for k,w in moving(p['notes']):
            a,n=m[k];v=p['notes'][k]
            if not key_given or k=='out' and not ch:continue
            print(f'  {w} (within 1 in 10 or one note, the melody has {a} of {n}): {f(abs(round(a/n*10)-v)<=1 or abs(a-v/10*n)<=1+1e-9)}' if n else f'  {w}: does not arise')
if __name__=='__main__':
    A=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);A.add_argument('do',choices=['kinds','cards','plan','check']);A.add_argument('file',nargs='?');A.add_argument('--kind',default='rs200');A.add_argument('--n',type=int,default=3);A.add_argument('--seed',type=int,default=1);A.add_argument('--id');A.add_argument('--plan');A.add_argument('--key');A.add_argument('--chords');A.add_argument('--bar1',type=float,default=0)
    a=A.parse_args()
    if a.do=='kinds':kinds()
    elif a.do=='cards':cards(a.kind)
    elif a.do=='plan':plan(a.kind,a.n,a.seed,a.id)
    elif not a.file:A.error('check needs a MIDI file')
    else:check(a.file,a.plan,a.key,a.chords,a.bar1)
