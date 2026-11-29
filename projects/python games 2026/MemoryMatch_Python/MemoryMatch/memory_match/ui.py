"""Scalable vector-based Tkinter desktop interface."""
import math
import time
import tkinter as tk
from .engine import Game, DIFFICULTIES, SYMBOLS
from .storage import Records

BG='#0b1020'; PANEL='#111a2e'; BORDER='#25334d'; TEXT='#edf3ff'; MUTED='#8e9db8'; ACCENT='#72f1cf'; BLUE='#7da6ff'; PURPLE='#b5a0ff'
COLORS=['#7ce8ff','#ffd47d','#b6a4ff','#f9b46b','#ff89a8','#70edb0','#ffda7c','#7fa9ff','#e89dff','#78e8d9','#f3c08f','#a6b8ff']
W,H=1120,760

class MemoryApp:
    def __init__(self, root=None, records=None):
        self.root=root or tk.Tk()
        self.root.title('Memory Match | Focus & Play')
        self.root.geometry('1120x760')
        self.root.minsize(800,550)
        self.root.configure(bg=BG)
        self.canvas=tk.Canvas(self.root,bg=BG,highlightthickness=0, takefocus=1)
        self.canvas.pack(fill='both',expand=True)
        self.records=records or Records()
        self.level='Medium'; self.sound=False; self.scale=1; self.ox=self.oy=0
        self.hover=None; self.targets=[]; self.pending=None; self.frame_job=None
        self.game=None; self.session=0; self.focus=None
        self.canvas.bind('<Configure>',self.resize)
        self.canvas.bind('<Motion>',self.motion)
        self.canvas.bind('<Leave>',self.leave)
        self.canvas.bind('<Button-1>',self.click)
        self.root.bind('<KeyPress>',self.key)
        self.root.protocol('WM_DELETE_WINDOW',self.root.destroy)
        self.new_game()
        self.tick()
        self.canvas.focus_set()

    def run(self): self.root.mainloop()
    def new_game(self, level=None):
        if self.pending is not None:
            self.root.after_cancel(self.pending); self.pending=None
        self.session+=1
        self.level=level or self.level
        self.game=Game(self.level)
        self.elapsed=0.0; self.started=None; self.paused=False; self.complete=False; self.show_result=False; self.new_record=False
        self.status='Choose any two cards to find a pair.'
        self.focus=None; self.hover=None
        self.draw()

    def seconds(self):
        return int(self.elapsed+(time.monotonic()-self.started if self.started is not None else 0))
    def stop_clock(self):
        if self.started is not None:
            self.elapsed+=time.monotonic()-self.started; self.started=None
    def toggle_pause(self):
        if self.complete: return
        self.paused=not self.paused
        if self.paused: self.stop_clock()
        elif self.game.moves or self.game.open or self.game.pairs: self.started=time.monotonic()
        self.draw()
    def toggle_sound(self):
        self.sound=not self.sound
        if self.sound: self.beep()
        self.draw()
    def beep(self):
        if self.sound:
            try: self.root.bell()
            except tk.TclError: pass
    def flip(self, i):
        if self.paused or self.complete: return
        move=self.game.flip(i)
        if move.kind=='ignored': return
        if self.started is None: self.started=time.monotonic()
        if move.kind=='first': self.status='Find its matching symbol.'
        elif move.kind=='miss':
            self.status='Not quite. Keep exploring!'
            token=self.session
            self.pending=self.root.after(850,lambda:self.hide_miss(token))
        else:
            self.beep(); self.status='Great match! Keep the streak going.'
            if move.kind=='win':
                self.stop_clock(); self.complete=True; self.show_result=True
                self.new_record=self.records.submit(self.level,self.game.score,self.game.moves,self.seconds())
                self.status='All pairs matched! Excellent work.'
        self.draw()
    def hide_miss(self, token):
        self.pending=None
        if token==self.session:
            self.game.conceal(); self.status='Try another pair.'; self.draw()
    def tick(self):
        if self.started is not None:
            self.draw()
        self.root.after(300,self.tick)
    def resize(self, e):
        self.scale=min(e.width/W,e.height/H)
        self.ox=(e.width-W*self.scale)/2; self.oy=(e.height-H*self.scale)/2
        self.draw()
    def hit(self,x,y):
        x=(x-self.ox)/self.scale; y=(y-self.oy)/self.scale
        for key, rect, fn in reversed(self.targets):
            a,b,c,d=rect
            if a<=x<=c and b<=y<=d: return key,fn
        return None,None
    def motion(self,e):
        key,_=self.hit(e.x,e.y)
        if key!=self.hover:
            self.hover=key; self.canvas.config(cursor='hand2' if key is not None else ''); self.draw()
    def leave(self,e):
        self.hover=None; self.canvas.config(cursor=''); self.draw()
    def click(self,e):
        self.canvas.focus_set(); key,fn=self.hit(e.x,e.y)
        if fn:
            if isinstance(key,int): self.focus=key
            fn()
    def key(self,e):
        k=e.keysym.lower()
        if k=='r': self.new_game(); return
        if k=='escape' or k=='p': self.toggle_pause(); return
        if k=='m': self.toggle_sound(); return
        if self.paused or self.complete: return
        n=len(self.game.cards)
        if k in ('left','right','up','down'):
            if self.focus is None: self.focus=0
            else: self.focus=(self.focus+{'left':-1,'right':1,'up':-self.game.cols,'down':self.game.cols}[k])%n
            self.draw()
        elif k in ('space','return') and self.focus is not None: self.flip(self.focus)
    def xy(self,x,y): return self.ox+x*self.scale,self.oy+y*self.scale
    def coords(self, pts): return [v for i in range(0,len(pts),2) for v in self.xy(pts[i],pts[i+1])]
    def rect(self,x,y,w,h,fill,outline='',width=1):
        self.canvas.create_rectangle(*self.coords([x,y,x+w,y+h]),fill=fill,outline=outline,width=max(1,width*self.scale))
    def round(self,x,y,w,h,r,fill,outline='',width=1):
        r=min(r,w/2,h/2)
        pts=[x+r,y,x+r,y,x+w-r,y,x+w-r,y,x+w,y,x+w,y+r,x+w,y+r,x+w,y+h-r,x+w,y+h-r,x+w,y+h,x+w-r,y+h,x+w-r,y+h,x+r,y+h,x+r,y+h,x,y+h,x,y+h-r,x,y+h-r,x,y+r,x,y+r,x,y]
        self.canvas.create_polygon(*self.coords(pts),smooth=True,splinesteps=18,fill=fill,outline=outline,width=max(1,width*self.scale))
    def line(self,pts,fill,width=1): self.canvas.create_line(*self.coords(pts),fill=fill,width=max(1,width*self.scale),capstyle='round',joinstyle='round')
    def oval(self,x,y,w,h,fill,outline='',width=1): self.canvas.create_oval(*self.coords([x,y,x+w,y+h]),fill=fill,outline=outline,width=max(1,width*self.scale))
    def poly(self,pts,fill,outline=''): self.canvas.create_polygon(*self.coords(pts),fill=fill,outline=outline)
    def text(self,x,y,s,size=14,color=TEXT,bold=False,anchor='w'):
        self.canvas.create_text(*self.xy(x,y),text=s,fill=color,font=('Segoe UI',max(8,round(size*self.scale)),'bold' if bold else 'normal'),anchor=anchor)
    def target(self,key,x,y,w,h,fn): self.targets.append((key,(x,y,x+w,y+h),fn))
    def button(self,key,x,y,w,h,label,fn,primary=False,selected=False):
        hover=self.hover==key
        fill=('#a0ffe8' if hover else ACCENT) if primary else ('#233e48' if selected else '#263751' if hover else '#19253b')
        self.round(x,y,w,h,10,fill,ACCENT if selected else '' if primary else BORDER)
        self.text(x+w/2,y+h/2,label,12,BG if primary else ACCENT if selected else TEXT,True,'center')
        self.target(key,x,y,w,h,fn)
    def icon(self, name, x,y,r,color):
        def p(points): self.poly([v for a,b in points for v in (x+a*r,y+b*r)],color)
        def circle(a,b,rr,fill=color): self.oval(x+(a-rr)*r,y+(b-rr)*r,2*rr*r,2*rr*r,fill)
        if name=='diamond': p([(0,-1),(.85,0),(0,1),(-.85,0)])
        elif name=='star': p([(math.cos(-math.pi/2+i*math.pi/5)*(1 if i%2==0 else .44),math.sin(-math.pi/2+i*math.pi/5)*(1 if i%2==0 else .44)) for i in range(10)])
        elif name=='moon':
            # Crescent as one polygon, no background-dependent mask.
            a=[(math.cos(math.radians(t)),math.sin(math.radians(t))) for t in range(55,306,10)]
            b=[(.45+.85*math.cos(math.radians(t)),.85*math.sin(math.radians(t))) for t in range(252,107,-8)]
            p(a+b)
        elif name=='bolt': p([(.12,-1),(-.75,.12),(-.1,.12),(-.22,1),(.8,-.25),(.12,-.25)])
        elif name=='heart':
            pts=[]
            for i in range(60):
                t=2*math.pi*i/60; pts.append((math.sin(t)**3,-(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/17))
            p(pts)
        elif name=='leaf':
            p([(-.9,.85),(-.85,-.15),(-.25,-.85),(.9,-.9),(.85,.15),(.25,.8)])
            self.line([x-.65*r,y+.55*r,x+.6*r,y-.58*r],'#17334a',2)
        elif name=='sun':
            circle(0,0,.49)
            for i in range(8):
                t=i*math.pi/4; self.line([x+.68*r*math.cos(t),y+.68*r*math.sin(t),x+r*math.cos(t),y+r*math.sin(t)],color,3)
        elif name=='ring': self.oval(x-.8*r,y-.8*r,1.6*r,1.6*r,'',color,5)
        elif name=='flower':
            for i in range(6):
                t=i*math.pi/3; circle(.56*math.cos(t),.56*math.sin(t),.36)
            circle(0,0,.25,'#25334d')
        elif name=='kite':
            p([(0,-1),(.82,-.1),(0,.7),(-.82,-.1)]); self.line([x,y+.6*r,x-.2*r,y+.85*r,x+.12*r,y+1.1*r],color,2)
        elif name=='crown': p([(-1,-.65),(-.52,-.1),(0,-.8),(.52,-.1),(1,-.65),(.72,.65),(-.72,.65)])
        elif name=='planet':
            circle(0,0,.65); self.line([x-r,y+.25*r,x-.5*r,y+.42*r,x+.9*r,y-.5*r],color,4)
    def draw(self):
        if self.game is None: return
        c=self.canvas; c.delete('all'); self.targets=[]; g=self.game
        self.rect(0,0,W,H,BG)
        # Header
        self.round(34,24,48,48,13,'#153e43'); self.icon('diamond',58,48,14,ACCENT)
        self.text(96,36,'MEMORY MATCH',23,TEXT,True); self.text(97,60,'FOCUS  /  PLAY  /  IMPROVE',10,MUTED,True)
        self.button('sound',807,30,125,36,'Sound: '+('ON' if self.sound else 'OFF'),self.toggle_sound)
        self.button('pause',942,30,144,36,'Resume  [P]' if self.paused else 'Pause  [P]',self.toggle_pause)
        self.line([34,90,1086,90],BORDER)
        # Sidebar
        self.round(34,110,255,608,18,PANEL,BORDER)
        self.text(54,140,'GAME MODE',11,MUTED,True)
        for i,(name,(cols,rows)) in enumerate(DIFFICULTIES.items()):
            y=158+i*50; self.button('level-'+name,54,y,215,42,f'{name}    /    {cols*rows} cards',lambda n=name:self.new_game(n),selected=self.level==name)
        self.line([54,315,269,315],BORDER)
        self.text(54,340,'YOUR PROGRESS',11,MUTED,True)
        self.text(54,371,f'{g.pairs} / {g.total_pairs} pairs',18,TEXT,True)
        self.round(54,393,215,9,4,'#24324b')
        if g.pairs: self.round(54,393,215*g.pairs/g.total_pairs,9,4,ACCENT)
        self.text(54,425,'Accuracy',12,MUTED); self.text(269,425,f'{g.accuracy}%',14,ACCENT,True,'e')
        self.text(54,453,'Current streak',12,MUTED); self.text(269,453,str(g.streak),14,TEXT,True,'e')
        self.line([54,477,269,477],BORDER)
        self.text(54,501,'PERSONAL BEST',11,MUTED,True)
        best=self.records.best(self.level)
        self.text(54,532,f"{best['score']:,} pts" if best else 'No record yet',19,TEXT,True)
        self.text(54,556,f"{best['moves']} moves  /  {best['seconds']} sec" if best else 'Finish a round to set one.',11,MUTED)
        self.button('new',54,585,215,47,'New game  [R]',self.new_game,primary=True)
        self.text(54,659,'KEYBOARD',10,MUTED,True)
        self.text(54,681,'Arrows + Enter to flip',11,MUTED)
        self.text(54,698,'P pause  /  M sound',11,MUTED)
        # Stats
        for i,(name,value,color) in enumerate([('SCORE',f'{g.score:,}',ACCENT),('MOVES',str(g.moves),TEXT),('TIME',f'{self.seconds()//60:02}:{self.seconds()%60:02}',BLUE)]):
            x=309+i*263
            self.round(x,110,251,82,15,PANEL,BORDER); self.text(x+17,132,name,11,MUTED,True); self.text(x+17,162,value,27,color,True)
        self.round(309,207,777,511,18,PANEL,BORDER)
        self.text(331,232,'THE MEMORY GRID',12,TEXT,True)
        self.text(1064,232,f'{self.level.upper()}  /  {g.cols} x {g.rows}',11,MUTED,True,'e')
        # Equal-sized grid centered in remaining area
        gap=12; cw=min(156,(727-(g.cols-1)*gap)/g.cols); ch=min(126,(405-(g.rows-1)*gap)/g.rows)
        x0=309+(777-(cw*g.cols+gap*(g.cols-1)))/2; y0=251+(421-(ch*g.rows+gap*(g.rows-1)))/2
        for i,name in enumerate(g.cards):
            x=x0+(i%g.cols)*(cw+gap); y=y0+(i//g.cols)*(ch+gap)
            matched=i in g.matched; face=matched or i in g.open
            if self.paused: face=False
            hover=self.hover==i and not g.locked and not matched and not self.paused
            col='#174137' if matched and not self.paused else '#293958' if face else '#22344e' if hover else '#1a2942'
            edge=ACCENT if matched and not self.paused else BLUE if face or hover or (self.focus==i and not self.paused) else '#324663'
            self.round(x,y,cw,ch,12,col,edge,2 if face or hover or self.focus==i else 1)
            if face:
                color=COLORS[SYMBOLS.index(name)]
                self.icon(name,x+cw/2,y+ch/2,min(cw,ch)*.27,color)
                if matched:
                    self.oval(x+cw-20,y+8,12,12,ACCENT); self.line([x+cw-17,y+14,x+cw-15,y+16,x+cw-11,y+11],BG,1.5)
            else:
                self.round(x+cw/2-15,y+ch/2-15,30,30,8,'#243957','#3b5376')
                self.text(x+cw/2,y+ch/2,'?',15,'#8ba6cf',True,'center')
            if not self.paused and not self.complete and not matched: self.target(i,x,y,cw,ch,lambda i=i:self.flip(i))
        self.text(331,694,self.status,12,ACCENT if g.streak else MUTED)
        self.text(34,741,'MEMORY LAB  /  DESKTOP EDITION',10,MUTED,True); self.text(1086,741,'v1.0  •  OFFLINE GAME',10,MUTED,True,'e')
        if self.paused or self.show_result:
            # Modal: discard all underlying click targets.
            self.targets=[]
            self.round(460,282,476,310,22,'#0c1425','#526784',2)
            self.oval(668,303,60,60,'#193d40'); self.icon('star' if self.complete else 'diamond',698,333,20,ACCENT)
            self.text(698,389,'Round complete!' if self.complete else 'Game paused',28,TEXT,True,'center')
            message=('New personal best!' if self.new_record else 'All pairs discovered.') if self.complete else 'Your cards are hidden. Resume when ready.'
            self.text(698,422,message,13,ACCENT if self.new_record else MUTED,False,'center')
            if self.complete: self.text(698,458,f'{g.score:,} points  /  {g.moves} moves  /  {self.seconds()} sec',14,TEXT,True,'center')
            self.button('modal-main',540,494,316,45,'Play again' if self.complete else 'Resume game',self.new_game if self.complete else self.toggle_pause,primary=True)
            self.button('modal-secondary',540,548,316,30,'New round' if self.paused else 'Back to board',self.new_game if self.paused else self.dismiss_complete)
    def dismiss_complete(self):
        # Keep the completed round immutable, but allow browsing the final board.
        self.show_result=False; self.draw()
