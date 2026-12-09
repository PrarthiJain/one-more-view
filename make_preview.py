from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from tomography import analyze, project

root = Path(__file__).parent
def font(size):
    return ImageFont.truetype("DejaVuSans.ttf", size)
tile = np.array([[1,0,0,1,0],[0,1,1,0,0],[1,0,0,0,1],[0,0,1,1,0],[0,1,0,0,1]],dtype=np.uint8)
base = {(1,0):[2]*5,(0,1):[2]*5}
frames = []
for d, title, sub in [(None,"2,040 objects cast these two shadows","Every row and column contains two filled cells."),((1,1),"At 45 degrees, 18 objects still fit","The two witnesses below agree with all three scans."),((2,-1),"At -26.6 degrees, only one object fits","The recommended third scan identifies this particular hidden tile.")]:
    obs = dict(base)
    if d:
        obs[d] = project(tile,d)[0].tolist()
    r = analyze(5,obs)
    frame = Image.new('RGB',(870,420),'#101c20')
    draw = ImageDraw.Draw(frame)
    draw.text((30,20),'ONE MORE VIEW   /   DISCRETE TOMOGRAPHY',font=font(16),fill='#92c7bd')
    draw.text((30,55),title,font=font(34),fill='#f0f7ed')
    draw.text((30,112),sub,font=font(19),fill='#c3d3ce')
    for x, grid, label in zip((48,336,620),[*r['witnesses'],r['occupancy']],('Witness A','Witness B','Occupancy probability')):
        for y,row in enumerate(grid):
            for j,p in enumerate(row):
                px,py = x+j*35,170+y*35
                color=tuple(int(a+(b-a)*p) for a,b in zip((34,55,59),(241,194,109)))
                draw.rectangle((px,py,px+32,py+32),fill=color)
        draw.text((x,360),label,font=font(18),fill='#f0f7ed')
    frames.append(frame)
frames[0].save(root/'preview.gif',save_all=True,append_images=frames[1:],duration=[3500,3500,4500],loop=0)
