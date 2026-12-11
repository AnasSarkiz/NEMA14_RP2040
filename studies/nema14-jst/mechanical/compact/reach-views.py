"""Render the fastened assembly in four service positions with the same CAD camera."""
import json, platform, shutil, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageChops

here=Path(__file__).resolve().parent
mac=Path('/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD')
exe=['arch','-x86_64',str(mac)] if platform.system()=='Darwin' and mac.exists() else [shutil.which('openscad') or 'openscad']
views=[('Both USB plugs seated','Blue · PD   /   Copper · DATA   /   JST fully seated',[0,0],0,False),
       ('Motor harness withdrawn','Both USB plugs stay seated. Jaws pull the housing 10 mm.',[0,0],10,True),
       ('PD withdrawn','12 mm straight travel with DATA and JST seated.',[12,0],0,False),
       ('DATA withdrawn','12 mm straight travel with PD and JST seated.',[0,12],0,False)]
sheet=Image.new('RGB',(1560,1125),'#f8faf9')
draw=ImageDraw.Draw(sheet)
def label(x,y,text,size,bold=False):
    path=Path('/System/Library/Fonts/Supplemental')/('Arial Bold.ttf' if bold else 'Arial.ttf')
    font=ImageFont.truetype(str(path) if path.exists() else ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'),size)
    draw.text((x,y),text,font=font,anchor='lt',fill='#1c3540')
label(47,29,'NEMA14 JST  |  Closed-case connector access',39,True)
label(48,89,'35 × 35 mm case · two short and two long screws installed · straight plug and service-tool motions',23)
with tempfile.TemporaryDirectory() as tmp:
    def view(index):
        title,caption,trans,stroke,tool=views[index]
        args={'mode':'assembled','show_grip':tool,'usb_shift':trans,'service_travel':stroke}
        p=Path(tmp)/(str(index)+'.png')
        # Eye on +X/+Y, looking back at both connector faces.
        subprocess.run([*exe,'--imgsize=750,405','--projection=o','--colorscheme=Tomorrow',
                        '--camera=99,119,89,6,18,6',*[a for k,v in args.items() for a in ('-D',k+'='+json.dumps(v))],
                        '-o',str(p),str(here/'assembly.scad')],check=True,capture_output=True)
        return Image.open(p).convert('RGB')
    with ThreadPoolExecutor(max_workers=2) as pool:pics=list(pool.map(view,range(4)))
    bg=pics[0].getpixel((0,0)); boxes=[ImageChops.difference(im,Image.new('RGB',im.size,bg)).getbbox() for im in pics]
    left,top,right,bottom=min(b[0] for b in boxes),min(b[1] for b in boxes),max(b[2] for b in boxes),max(b[3] for b in boxes)
    for i,(im,(title,caption,*_)) in enumerate(zip(pics,views)):
        x=45+775*(i%2);y=143+465*(i//2)
        label(x,y,title,28,True);label(x,y+43,caption,20)
        pic=im.crop((max(0,left-6),max(0,top-6),min(im.width,right+6),min(im.height,bottom+6)))
        ratio=min(716/pic.width,367/pic.height)
        pic=pic.resize((round(pic.width*ratio),round(pic.height*ratio)),Image.Resampling.LANCZOS)
        sheet.paste(pic,(x+(716-pic.width)//2,y+74))
label(48,1081,'Cable envelopes from Lindy 36902 and 36903. Gray block is a bench fixture. Grip force and kit-cable seating require physical checks.',19)
sheet.save(here/'reach-access.png')
