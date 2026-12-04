from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
base=Path(__file__).parent
im=Image.new("RGB",(1800,1060),"#fafbf9")
d=ImageDraw.Draw(im)
def txt(x,y,s,n,b=False):
    name="Arial Bold.ttf"if b else"Arial.ttf"
    f=Path("/System/Library/Fonts/Supplemental")/name
    font=ImageFont.truetype(str(f)if f.exists()else("DejaVuSans-Bold.ttf"if b else"DejaVuSans.ttf"),n)
    d.text((x,y),s,anchor="lt",fill="#213e42",font=font)
txt(55,35,"NEMA14 JST",54,True);txt(55,108,"Compact motor-harness access with the lid fastened",33)
for i,(name,title)in enumerate([("large-window","Previous opening"),("compact-seated","Fully seated"),("compact-gripped","Grip the housing"),("compact-withdrawn","Withdraw 10 mm")]):
    x=55+i*432;txt(x,200,title,26,True)
    pic=Image.open(base/(name+".png")).crop((120,95,750,690)).resize((408,385),Image.Resampling.LANCZOS)
    im.paste(pic,(x,254))
def rect(w,h,r,color):
    k=31;d.rounded_rectangle((355-w*k/2,844-h*k/2,355+w*k/2,844+h*k/2),radius=r*k,fill=color)
d.line((55,674,1745,674),fill="#b9c8c3",width=2)
rect(15.5,7.3,1,"#dce4e1");rect(5.8,3.6,.2,"#317082");rect(7.4,2.2,.15,"#317082");rect(5,2.8,.05,"#dfcfb7")
txt(670,715,"5.8 × 3.6 mm throat",32,True)
txt(670,768,"Two tool reliefs widen only the central 2.2 mm to 7.4 mm.",24)
txt(670,829,"78% less open area",32,True);txt(670,880,"Tan is the standard plug end. Gray shows the earlier 15.5 × 7.3 mm opening.",23)
txt(55,992,"35 × 35 mm case  ·  1.65 mm grip on plastic  ·  Confirm tool slip, extraction force and motor clearance on the coupon.",22)
im.save(base/"compact-access.png")
