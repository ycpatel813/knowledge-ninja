from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def font(size):
    for p in ("C:/Windows/Fonts/arial.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf","/System/Library/Fonts/Supplemental/Arial.ttf"):
        if Path(p).is_file(): return ImageFont.truetype(p,size)
    return ImageFont.load_default(size)
root=Path(__file__).resolve().parent/"samples"
root.mkdir(exist_ok=True)
for num,subtotal,tax,tot,degraded in [("KN-1048","2500.00","450.00","2950.00",False),("KN-1049","800.00","144.00","944.00",True)]:
    im=Image.new("RGB",(1120,1450),"#faf9f6")
    d=ImageDraw.Draw(im)
    d.rectangle((95,90,1025,240),fill="#13364a")
    d.text((125,122),"NORTHSTAR STATIONERY",font=font(51),fill="white")
    d.text((125,185),"FICTIONAL SAMPLE - NOT PAYABLE",font=font(26),fill="#c8e3e8")
    lines=["INVOICE",f"Invoice No: {num}","Invoice Date: 2026-12-17","Currency: INR","Description: Office supplies",f"Subtotal: {subtotal}",f"Tax: {tax}",f"Grand Total: {tot}"]
    for i,line in enumerate(lines):
        y=310+i*104
        d.text((125,y),line,font=font(61 if i==0 else 45),fill="#142334")
    if degraded:
        # The scanner clipped the bottom of the document; the faded number is unreadable.
        d.rectangle((395,1024,900,1120), fill="#f7f6f2")
        d.text((400,1038),tot,font=font(44),fill="#efeeea")
        im=im.filter(ImageFilter.GaussianBlur(2.6)).resize((630,816)).resize((1120,1450))
    im.save(root/(num+".pdf"),"PDF",resolution=144,quality=88)
    im.save(root/(num+".png"))
