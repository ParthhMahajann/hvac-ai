from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
root=Path(__file__).resolve().parents[1]
im=Image.new('RGB',(950,510),'#e7e7e0');d=ImageDraw.Draw(im)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',28)
bold=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',42)
d.rounded_rectangle((25,25,925,485),radius=10,fill='#f8f8f3',outline='#242424',width=5)
d.text((55,50),'CEDAR RIDGE DEMO EQUIPMENT',font=bold,fill='#202020')
d.line((55,115,890,115),fill='#333333',width=3)
for i,line in enumerate(['MANUFACTURER: FICTITIOUS CLIMATE WORKS','MODEL: CR-24X','SERIAL: FICT-00000?','INSTALL DATE: 2021-06-15','WARRANTY: PARTS ONLY - VERIFY LABOR','SYNTHETIC LABEL - NOT A REAL PRODUCT']):
    d.text((55,140+i*53),line,font=font,fill='#202020')
im.save(root/'web'/'equipment-label.png')
