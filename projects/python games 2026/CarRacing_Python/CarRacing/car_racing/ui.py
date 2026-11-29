import tkinter as tk
import time, math
from .engine import Race, WIDTH, HEIGHT, LANES, PLAYER_Y, ROAD_LEFT, ROAD_RIGHT, DIFFICULTY
from .storage import Records

BG='#0b1020'; PANEL='#111a2c'; LINE='#24334a'; WHITE='#f1f5f9'; MUTED='#8fa3bb'; CYAN='#2dd4bf'; GOLD='#fbbf24'
CARS=[('#ef4444','SCARLET GT'),('#38bdf8','AZURE RS'),('#a3e635','LIME SPORT'),('#fbbf24','GOLD R')]
KEYS={'left':'left','a':'left','right':'right','d':'right','up':'up','w':'up','down':'brake','s':'brake','space':'boost'}

class RacingApp:
    def __init__(self, root):
        self.root=root; root.title('VELOCITY / Arcade Racing'); root.configure(bg=BG)
        root.geometry('1040x760'); root.minsize(820,620)
        self.canvas=tk.Canvas(root,bg=BG,highlightthickness=0); self.canvas.pack(fill='both',expand=True)
        self.records=Records(); self.mode='ROOKIE'; self.car_index=0; self.race=Race(self.mode)
        self.state='menu'; self.keys=set(); self.buttons=[]; self.scale=1; self.ox=0; self.oy=0
        self.last=time.monotonic(); self.new_record=False
        root.bind('<KeyPress>',self.key_down); root.bind('<KeyRelease>',self.key_up)
        root.bind('<FocusOut>',self.focus_out); self.canvas.bind('<Button-1>',self.click); self.canvas.bind('<Motion>',self.hover)
        self.tick()
    def focus_out(self,event=None):
        self.keys.clear()
        if self.state=='playing': self.state='paused'
    def key_down(self,e):
        key=e.keysym.lower()
        if key in KEYS: self.keys.add(KEYS[key])
        elif key in ('escape','p'):
            if self.state=='playing': self.pause()
            elif self.state=='paused': self.resume()
            elif self.state=='over': self.menu()
        elif key=='return' and self.state in ('menu','over'): self.start()
        elif key=='r' and self.state=='over': self.start()
    def key_up(self,e):
        if e.keysym.lower() in KEYS: self.keys.discard(KEYS[e.keysym.lower()])
    def start(self):
        self.race=Race(self.mode); self.keys.clear(); self.state='playing'; self.new_record=False
    def pause(self): self.state='paused'; self.keys.clear()
    def resume(self): self.state='playing'; self.keys.clear()
    def menu(self): self.state='menu'; self.keys.clear()
    def choose_car(self,d): self.car_index=(self.car_index+d)%len(CARS)
    def tick(self):
        now=time.monotonic(); dt=min(.05, now-self.last); self.last=now
        if self.state=='playing':
            self.race.step(dt,self.keys)
            if not self.race.alive:
                self.state='over'; self.keys.clear(); self.new_record=self.records.save(self.mode,self.race.score)
        self.draw(); self.root.after(16,self.tick)
    def xy(self,x,y): return (self.ox+x*self.scale,self.oy+y*self.scale)
    def rect(self,x,y,w,h,fill,outline='',width=1):
        self.canvas.create_rectangle(*self.xy(x,y),*self.xy(x+w,y+h),fill=fill,outline=outline,width=max(1,int(width*self.scale)))
    def oval(self,x,y,w,h,fill,outline='',width=1):
        self.canvas.create_oval(*self.xy(x,y),*self.xy(x+w,y+h),fill=fill,outline=outline,width=max(1,int(width*self.scale)))
    def poly(self,pts,fill,outline=''):
        coords=[n for x,y in pts for n in self.xy(x,y)]; self.canvas.create_polygon(*coords,fill=fill,outline=outline)
    def text(self,x,y,s,size=14,color=WHITE,weight='normal',anchor='nw'):
        self.canvas.create_text(*self.xy(x,y),text=s,fill=color,font=('Segoe UI',max(8,int(size*self.scale)),weight),anchor=anchor)
    def button(self,x,y,w,h,label,action,active=False):
        self.rect(x,y,w,h,CYAN if active else '#1b2940',CYAN if active else LINE)
        self.text(x+w/2,y+h/2,label,13,BG if active else WHITE,'bold','center')
        self.buttons.append((x,y,w,h,action))
    def hit(self,e):
        x=(e.x-self.ox)/self.scale; y=(e.y-self.oy)/self.scale
        return next((a for bx,by,w,h,a in reversed(self.buttons) if bx<=x<=bx+w and by<=y<=by+h),None)
    def click(self,e):
        self.canvas.focus_set(); action=self.hit(e)
        if action: action()
    def hover(self,e): self.canvas.configure(cursor='hand2' if self.hit(e) else 'arrow')
    def car(self,x,y,color,player=False,scale=1):
        def r(a,b,w,h,c): self.rect(x+a*scale,y+b*scale,w*scale,h*scale,c)
        def p(points,c): self.poly([(x+a*scale,y+b*scale) for a,b in points],c)
        if player and self.race.boosting and self.state=='playing':
            p([(-15,36),(-8,74),(0,49),(8,76),(15,36)],'#38bdf8'); p([(-8,39),(0,64),(8,39)],'#fef08a')
        r(-29,-30,58,66,'#10151f'); r(-29,-30,9,23,'#05080f'); r(20,-30,9,23,'#05080f'); r(-29,13,9,24,'#05080f'); r(20,13,9,24,'#05080f')
        p([(-19,-46),(19,-46),(25,-30),(25,32),(18,45),(-18,45),(-25,32),(-25,-30)],color)
        p([(-18,-24),(18,-24),(15,-4),(-15,-4)],'#142b40'); p([(-14,12),(14,12),(18,27),(-18,27)],'#20394d')
        r(-3,-45,6,40,'#e2e8f0'); r(-3,4,6,8,'#e2e8f0'); r(-3,28,6,15,'#e2e8f0')
        r(-19,-40,10,5,'#fff7d6'); r(9,-40,10,5,'#fff7d6'); r(-20,35,10,5,'#fb7185'); r(10,35,10,5,'#fb7185')
        r(-23,40,46,5,'#172337')
    def draw(self):
        c=self.canvas; c.delete('all'); self.buttons=[]
        self.scale=max(.1,min(c.winfo_width()/1040,c.winfo_height()/760)); self.ox=(c.winfo_width()-1040*self.scale)/2; self.oy=(c.winfo_height()-760*self.scale)/2
        self.rect(0,0,1040,760,BG)
        self.text(24,16,'VELOCITY',25,WHITE,'bold'); self.text(177,29,'/ ARCADE RACING',11,CYAN,'bold')
        self.text(1016,31,'SEASON 01  •  ENDLESS',11,MUTED,'bold','ne')
        self.draw_road(); self.draw_hud()
        if self.state=='menu': self.draw_menu()
        elif self.state=='paused': self.draw_overlay('RACE PAUSED','Ready when you are.','RESUME RACE',self.resume)
        elif self.state=='over': self.draw_overlay('RACE OVER',f'SCORE  {self.race.score:,}    /    BEST  {self.records.best(self.mode):,}','RACE AGAIN',self.start)
        self.text(24,740,'VELOCITY STUDIO   /   PYTHON ARCADE',9,MUTED,'bold'); self.text(1016,740,'OFFLINE  •  LOCAL RECORDS',9,MUTED,'normal','ne')
    def draw_road(self):
        r=self.race; x=24; y=66
        self.rect(x,y,620,660,'#142d2d'); self.rect(x+ROAD_LEFT,y,ROAD_RIGHT-ROAD_LEFT,660,'#293241')
        self.rect(x+ROAD_LEFT+8,y,ROAD_RIGHT-ROAD_LEFT-16,660,'#303a49')
        for edge in (ROAD_LEFT,ROAD_RIGHT-10):
            self.rect(x+edge,y,10,660,'#dbe4ee')
            for i in range(-1,10):
                top=max(0,i*80+r.scroll); bottom=min(660,i*80+r.scroll+40)
                if bottom>top:self.rect(x+edge,y+top,10,bottom-top,'#ef4444')
        for lane in (232,388):
            for i in range(-1,10):
                top=max(0,i*80+r.scroll); bottom=min(660,i*80+r.scroll+35)
                if bottom>top:self.rect(x+lane-2,y+top,4,bottom-top,'#84909e')
        for side in (27,593):
            for i in range(-1,9):
                yy=i*100+r.scroll
                if 18<yy<642:
                    self.oval(x+side-14,y+yy-14,28,28,'#0e2424'); self.oval(x+side-9,y+yy-11,19,19,'#23634e')
        for o in r.objects:
            if 49<=o.y<=611:
                if o.kind=='car': self.car(x+o.x,y+o.y,o.color)
                else:
                    self.oval(x+o.x-13,y+o.y-13,26,26,'#d97706'); self.oval(x+o.x-10,y+o.y-10,20,20,GOLD,'#fef3c7',2); self.text(x+o.x,y+o.y,'$',12,'#92400e','bold','center')
        self.car(x+r.x,y+PLAYER_Y,CARS[self.car_index][0],True)
        self.rect(x,y,620,660,'',LINE,2)
        if self.state=='playing': self.text(x+18,y+14,'LIVE RACE',10,CYAN,'bold')
    def draw_hud(self):
        r=self.race; x=666
        self.rect(x,66,350,660,PANEL,LINE)
        self.text(x+22,85,'RACE TELEMETRY',13,MUTED,'bold'); self.text(x+22,112,f'{r.score:06,d}',39,WHITE,'bold')
        self.text(x+22,174,'CURRENT SCORE',10,CYAN,'bold'); self.text(x+22,207,'PERSONAL BEST',11,MUTED,'bold'); self.text(x+328,204,f'{self.records.best(self.mode):,}',17,WHITE,'bold','ne')
        self.rect(x+22,239,306,1,LINE)
        self.text(x+22,258,'SPEED',11,MUTED,'bold'); self.text(x+22,278,str(r.kmh),43,WHITE,'bold'); self.text(x+145,311,'KM/H',13,CYAN,'bold')
        self.rect(x+22,339,306,7,'#25354a'); self.rect(x+22,339,306*min(1,r.kmh/370),7,CYAN)
        self.text(x+22,365,'NITRO / BOOST',11,MUTED,'bold'); self.text(x+328,365,f'{int(r.nitro)}%',11,GOLD,'bold','ne')
        self.rect(x+22,390,306,9,'#25354a'); self.rect(x+22,390,306*r.nitro/100,9,GOLD)
        for a,b,c in [('DISTANCE',f'{int(r.distance):,} m',420),('COINS',str(r.coins),451),('OVERTAKES',str(r.passed),482),('LEVEL',str(r.level),513)]:
            self.text(x+22,c,a,11,MUTED,'bold'); self.text(x+328,c,b,13,WHITE,'bold','ne')
        self.rect(x+22,548,306,1,LINE); self.text(x+22,566,'DRIVING CONTROLS',11,CYAN,'bold')
        self.text(x+22,590,'←  →  /  A  D       Steer',12); self.text(x+22,614,'↑  ↓  /  W  S       Gas / brake',12); self.text(x+22,638,'SPACE                 Nitro',12)
        if self.state=='playing': self.button(x+22,670,306,36,'II  PAUSE  [P]',self.pause)
        else: self.text(x+22,681,'P / ESC   Pause or resume',11,MUTED)
    def draw_menu(self):
        self.rect(77,119,514,540,'#101a2b',LINE,2)
        self.text(334,146,'ENDLESS HIGHWAY',11,CYAN,'bold','n'); self.text(334,173,'READY TO RACE?',27,WHITE,'bold','n')
        self.text(334,218,'Dodge traffic. Collect coins. Break your record.',12,MUTED,'normal','n')
        self.text(105,258,'01  /  SELECT YOUR CAR',11,MUTED,'bold')
        self.car(334,340,CARS[self.car_index][0],False,1.3)
        self.button(113,320,58,40,'<',lambda:self.choose_car(-1)); self.button(497,320,58,40,'>',lambda:self.choose_car(1))
        self.text(334,410,CARS[self.car_index][1],14,WHITE,'bold','center')
        self.text(105,444,'02  /  DIFFICULTY',11,MUTED,'bold')
        for i,mode in enumerate(DIFFICULTY): self.button(105+i*155,470,148,42,mode,lambda m=mode:setattr(self,'mode',m),self.mode==mode)
        self.button(105,539,458,56,'START RACE  /  ENTER',self.start,True)
        self.text(334,622,'Keyboard controls  •  Local high scores',11,MUTED,'normal','center')
    def draw_overlay(self,title,subtitle,action_label,action):
        self.rect(82,237,504,290,'#101a2b',LINE,2)
        self.text(334,265,'NEW PERSONAL BEST' if self.new_record and self.state=='over' else 'VELOCITY / ARCADE',11,CYAN,'bold','n')
        self.text(334,298,title,31,WHITE,'bold','n'); self.text(334,351,subtitle,13,MUTED,'bold','n')
        self.button(111,395,446,50,action_label,action,True); self.button(111,459,446,40,'MAIN MENU',self.menu)
