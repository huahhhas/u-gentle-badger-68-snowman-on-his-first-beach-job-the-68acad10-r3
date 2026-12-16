#!/usr/bin/env python3
"""Snowman on his first beach job: procedural 1024x1024 PNG, stdlib only."""
import math, os, struct, zlib

W = H = 1024
px = bytearray(W * H * 3)

def blend(x, y, c, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1:
            px[i], px[i+1], px[i+2] = c
        else:
            px[i]   = int(px[i]   * (1-a) + c[0]*a)
            px[i+1] = int(px[i+1] * (1-a) + c[1]*a)
            px[i+2] = int(px[i+2] * (1-a) + c[2]*a)

def rect(x0, y0, x1, y1, c, a=1.0):
    for y in range(max(0,int(y0)), min(H,int(y1))):
        for x in range(max(0,int(x0)), min(W,int(x1))):
            blend(x, y, c, a)

def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(max(0,int(cy-ry)), min(H,int(cy+ry+1))):
        t = (y-cy)/ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1-t*t)
        for x in range(max(0,int(cx-dx)), min(W,int(cx+dx+1))):
            blend(x, y, c, a)

def circle(cx, cy, r, c, a=1.0):
    ellipse(cx, cy, r, r, c, a)

def ring(cx, cy, rx, ry, thick, c, a=1.0, a0=0, a1=360):
    steps = max(60, int(max(rx, ry)*4))
    for i in range(steps+1):
        ang = math.radians(a0 + (a1-a0)*i/steps)
        circle(cx+rx*math.cos(ang), cy+ry*math.sin(ang), thick, c, a)

def poly(pts, c, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(max(0,int(min(ys))), min(H,int(max(ys)+1))):
        nodes = []
        n = len(pts)
        for i in range(n):
            x1,y1 = pts[i]; x2,y2 = pts[(i+1)%n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            for x in range(max(0,int(nodes[i])), min(W,int(nodes[i+1]+1))):
                blend(x, y, c, a)

def line(x1, y1, x2, y2, thick, c, a=1.0):
    dist = max(1, int(math.hypot(x2-x1, y2-y1)))
    for i in range(dist+1):
        t = i/dist
        circle(x1+(x2-x1)*t, y1+(y2-y1)*t, thick, c, a)

def rrect(x0, y0, x1, y1, r, c, a=1.0):
    rect(x0+r, y0, x1-r, y1, c, a); rect(x0, y0+r, x1, y1-r, c, a)
    for cx, cy in [(x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)]:
        circle(cx, cy, r, c, a)

def lerp(c1, c2, t):
    return tuple(int(c1[i]+(c2[i]-c1[i])*t) for i in range(3))

# ---------- background: sky, sea, sand ----------
for y in range(0, 560):
    rect(0, y, W, y+1, lerp((38,165,225), (190,242,255), y/560))
for y in range(520, 730):
    rect(0, y, W, y+1, lerp((0,150,180), (20,205,200), (y-520)/210))
for y in range(700, H):
    rect(0, y, W, y+1, lerp((255,224,150), (255,190,105), (y-700)/324))
# sun with rays (top right)
for k in range(12):
    ang = k*math.pi/6 + 0.25
    line(858+120*math.cos(ang), 138+120*math.sin(ang),
         858+178*math.cos(ang), 138+178*math.sin(ang), 13, (255,190,40))
circle(858, 138, 112, (255,205,45)); circle(858, 138, 96, (255,224,80))
# sun face: smug grin + sunglasses
rrect(788, 108, 842, 142, 14, (35,35,55)); rrect(868, 108, 922, 142, 14, (35,35,55))
line(842, 120, 868, 120, 5, (35,35,55))
ring(858, 160, 38, 26, 6, (180,105,10), a0=15, a1=165)
# clouds
for cx, cy, s in [(170,130,1.0),(430,84,0.7),(650,205,0.6)]:
    for dx,dy,r in [(-70,10,42),(0,-16,56),(72,8,44),(0,18,50)]:
        ellipse(cx+dx*s, cy+dy*s, r*s, r*0.62*s, (255,255,255), 0.95)
# sea sparkles + foam waves
for i in range(46):
    x = (i*197) % 1000 + 10; y = 545 + (i*53) % 150
    line(x, y, x+34, y, 4, (190,250,250), 0.75)
for base, amp in [(712,10),(742,8)]:
    for x in range(0, W, 4):
        y = base + amp*math.sin(x/58.0)
        circle(x, y, 7, (255,252,235), 0.9)
# sand speckles
for i in range(240):
    x = (i*389) % 1024; y = 760 + (i*167) % 250
    circle(x, y, 3, (238,170,90), 0.6)
# seagulls
for cx, cy in [(300,250),(520,190),(95,255)]:
    ring(cx-26, cy, 28, 16, 5, (40,70,100), a0=200, a1=335)
    ring(cx+26, cy, 28, 16, 5, (40,70,100), a0=205, a1=340)

# ---------- ice-cream cart (right) ----------
# shadow
ellipse(800, 920, 215, 34, (215,140,70), 0.55)
# awning pole + striped canopy
line(958, 470, 958, 880, 9, (120,75,45))
for i in range(6):
    x0 = 640 + i*58
    rect(x0, 404, x0+58, 468, (240,70,95) if i%2==0 else (255,248,238))
    ellipse(x0+29, 468, 29, 16, (240,70,95) if i%2==0 else (255,248,238))
rect(632, 388, 996, 404, (200,45,75))
# cart body
rrect(655, 640, 975, 860, 26, (255,252,245))
rrect(655, 640, 975, 700, 26, (20,175,190))
rect(655, 700, 975, 716, (240,70,95))
# glass tubs with scoops
for i, col in enumerate([(255,120,165),(150,230,170),(255,205,90)]):
    x = 690 + i*96
    rrect(x, 735, x+78, 812, 12, (205,240,250))
    circle(x+24, 742, 21, col); circle(x+54, 742, 21, col); circle(x+39, 726, 22, col)
    circle(x+32, 718, 6, (255,255,255), 0.8)
# big cone sign on cart (no text)
poly([(815,838),(845,838),(830,888)], (215,145,70))
line(818,850,842,850,3,(170,105,45)); line(822,866,838,866,3,(170,105,45))
# wheels + handle
circle(720, 890, 42, (60,55,70)); circle(720, 890, 17, (220,225,235))
circle(915, 890, 42, (60,55,70)); circle(915, 890, 17, (220,225,235))
line(655, 720, 612, 690, 9, (120,75,45))

# ---------- beach umbrella (left) ----------
line(150, 470, 205, 850, 8, (140,95,55))
for i in range(5):
    a0 = math.pi + i*math.pi/5; a1 = math.pi + (i+1)*math.pi/5
    pts = [(150,470)] + [(150+215*math.cos(a0+(a1-a0)*j/8),
                          470+150*math.sin(a0+(a1-a0)*j/8)) for j in range(9)]
    poly(pts, (255,170,40) if i%2==0 else (255,250,240))
circle(150, 318, 12, (240,70,95))

# ---------- snowman (centre hero) ----------
ellipse(420, 938, 265, 42, (120,210,235), 0.85)      # melt puddle
ellipse(420, 930, 200, 30, (175,235,250), 0.9)
for dx, dy, r in [(-230,18,26),(235,10,32),(-150,34,20),(170,32,22)]:
    ellipse(420+dx, 938+dy, r, r*0.4, (150,225,248), 0.9)
# stick arms (behind body)
line(330, 620, 205, 520, 11, (110,70,40))
line(205, 520, 168, 470, 8, (110,70,40)); line(205, 520, 150, 525, 8, (110,70,40))
line(205, 520, 185, 460, 8, (110,70,40))
line(515, 615, 640, 545, 11, (110,70,40))             # arm to cone
line(640, 545, 675, 505, 8, (110,70,40)); line(640, 545, 685, 555, 8, (110,70,40))
# body spheres with blue shade + outline feel
for cx, cy, r in [(420,790,168),(420,600,128),(425,435,102)]:
    circle(cx+10, cy+12, r, (165,215,245))
    circle(cx, cy, r, (255,255,255))
    ellipse(cx-r*0.38, cy-r*0.42, r*0.34, r*0.22, (255,255,255))
    ring(cx, cy, r, r, 4, (150,200,235), a0=300, a1=430)
# melting drips on body
for x, y, ln in [(300,700,66),(545,720,84),(345,520,54),(520,540,62),(330,395,44)]:
    rrect(x-11, y, x+11, y+ln, 11, (205,240,255))
    circle(x, y+ln+8, 10, (160,225,250))
# apron
poly([(345,560),(500,560),(545,830),(300,830)], (20,175,190))
poly([(345,560),(500,560),(515,640),(330,640)], (15,150,168))
rrect(385, 720, 465, 790, 12, (255,205,60))          # pocket
circle(425, 755, 17, (255,120,165)); poly([(414,766),(436,766),(425,792)], (215,145,70))
line(360, 560, 392, 512, 9, (20,175,190)); line(490, 560, 458, 512, 9, (20,175,190))
rect(322, 640, 528, 656, (255,205,60))
for i in range(7):
    circle(345+i*27, 648, 4, (200,150,30))
pts=[]
for i in range(10):
    ang=-math.pi/2+i*math.pi/5; r=26 if i%2==0 else 12
    pts.append((478+r*math.cos(ang), 600+r*math.sin(ang)))
poly(pts,(255,205,60))
# heat shimmer between sun and snowman
for hx in (600, 645, 690):
    for j in range(26):
        circle(hx+10*math.sin(j/4.0), 250+j*5, 5, (255,150,60), 0.55)
# bow tie
poly([(425,528),(372,505),(372,552)], (240,70,95))
poly([(425,528),(478,505),(478,552)], (240,70,95))
circle(425, 528, 15, (200,45,75))
# face: brave nervous grin
circle(388, 420, 13, (35,35,50)); circle(462, 420, 13, (35,35,50))
circle(392, 415, 4, (255,255,255)); circle(466, 415, 4, (255,255,255))
ring(388, 402, 26, 18, 6, (35,35,50), a0=205, a1=335)  # raised brave brows
ring(462, 402, 26, 18, 6, (35,35,50), a0=205, a1=335)
poly([(425,438),(425,462),(540,452)], (250,125,35))   # carrot nose
line(455,446,458,458,4,(215,95,25)); line(490,449,492,457,4,(215,95,25))
ellipse(425, 492, 30, 20, (120,45,55))                # brave grin
rect(400, 476, 450, 492, (255,255,255))
for dx in (-13, 0, 13):
    line(425+dx, 480, 425+dx, 490, 3, (190,200,215))
ellipse(425, 503, 15, 7, (255,130,150))
ellipse(345, 468, 24, 15, (255,150,160), 0.85)        # cheeks
ellipse(505, 468, 24, 15, (255,150,160), 0.85)
# sweat drops flying
for x, y, s in [(295,360,1.0),(270,430,0.8),(560,350,0.9),(590,430,0.7),(330,300,0.7)]:
    poly([(x,y-26*s),(x-14*s,y+10*s),(x+14*s,y+10*s)], (70,190,245))
    circle(x, y+10*s, 14*s, (70,190,245)); circle(x-4*s, y+6*s, 4*s, (220,250,255))
# straw hat, tilted, dripping
ellipse(415, 348, 138, 34, (250,205,95))
ellipse(415, 342, 138, 34, (255,220,125))
poly([(345,345),(360,275),(475,275),(488,345)], (255,215,110))
ellipse(417, 275, 58, 22, (255,222,130))
rect(352, 318, 482, 348, (240,70,95))
rrect(300, 352, 318, 402, 9, (205,240,255)); circle(309, 412, 9, (160,225,250))

# ---------- melting cone in raised hand ----------
poly([(648,470),(712,470),(680,585)], (225,155,75))
for i in range(4):
    line(655+i*4, 492+i*24, 705-i*4, 492+i*24, 4, (180,112,48))
circle(680, 452, 52, (255,120,165)); circle(648, 470, 30, (255,120,165))
circle(712, 470, 30, (255,145,185)); circle(680, 408, 30, (255,170,205))
circle(680, 382, 13, (225,40,70)); line(680,382,694,362,5,(90,140,60))
rrect(700, 470, 718, 545, 9, (255,150,190)); circle(709, 556, 10, (255,150,190))
rrect(640, 475, 656, 528, 8, (255,150,190)); circle(648, 538, 9, (255,150,190))
ellipse(662, 432, 16, 10, (255,255,255), 0.75)

# ---------- foreground props: crab, bucket, starfish ----------
ellipse(150, 955, 58, 34, (245,90,60))
circle(128, 918, 13, (245,90,60)); circle(172, 918, 13, (245,90,60))
circle(128, 914, 6, (30,30,45)); circle(172, 914, 6, (30,30,45))
circle(82, 925, 26, (245,90,60)); circle(218, 925, 26, (245,90,60))
poly([(82,925),(52,900),(66,940)], (255,225,205)); poly([(218,925),(248,900),(234,940)], (255,225,205))
for s in (-1, 1):
    for i in range(3):
        line(150+s*50, 965+i*8, 150+s*92, 982+i*10, 7, (220,70,45))
ring(150, 952, 24, 14, 5, (150,45,30), a0=20, a1=160)
# bucket + spade
poly([(255,880),(335,880),(322,972),(268,972)], (240,70,95))
rect(250, 868, 340, 888, (200,45,75))
line(258, 905, 215, 850, 10, (255,205,60))
poly([(215,850),(182,826),(172,864),(202,874)], (20,175,190))
# starfish
pts = []
for i in range(10):
    ang = -math.pi/2 + i*math.pi/5
    r = 44 if i % 2 == 0 else 19
    pts.append((620+r*math.cos(ang), 955+r*math.sin(ang)))
poly(pts, (255,150,60))
for dx, dy in [(0,0),(-16,-6),(16,-6),(0,16)]:
    circle(620+dx, 955+dy, 5, (225,110,40))

# ---------- write PNG ----------
def chunk(tag, data):
    c = struct.pack(">I", len(data)) + tag + data
    return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
raw = bytearray()
for y in range(H):
    raw.append(0)
    raw += px[y*W*3:(y+1)*W*3]
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))
out = "/output/entry.png"
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "wb") as f:
    f.write(png)
print(f"wrote {out} {len(png)} bytes {W}x{H}")
