# rebuild the per-act rotated field panels for Sanok 1920 deaths, scans 094-101 (acts 81-112)
# run from a dir holding 094.jpg .. 101.jpg (natives 3500x2883 from szukajwarchiwach unit 34524531)
from PIL import Image
tops={94:[400,985,1540,2065],95:[405,990,1548,2090],96:[388,980,1536,2074],97:[410,996,1552,2092],
      98:[402,980,1536,2060],99:[404,984,1540,2080],100:[430,940,1495,2020],101:[430,940,1495,2020]}
bott={94:[985,1540,2065,2600],95:[990,1548,2090,2620],96:[980,1536,2074,2620],97:[996,1552,2092,2620],
      98:[980,1536,2060,2600],99:[984,1540,2080,2600],100:[940,1495,2020,2525],101:[940,1495,2020,2525]}
acts={94:[81,82,83,84],95:[85,86,87,88],96:[89,90,91,92],97:[93,94,95,96],
      98:[97,98,99,100],99:[101,102,103,104],100:[105,106,107,108],101:[109,110,111,112]}
for scan,alist in acts.items():
    im=Image.open(f'{scan:03d}.jpg')
    for p in (0,2):
        pair=alist[p:p+2]
        y0=tops[scan][p]-15; y1=bott[scan][p+1]
        a=im.crop((1840,y0,2575,y1)).rotate(-90,expand=True)   # c6+c7+c8
        b=im.crop((2570,y0,3470,y1)).rotate(-90,expand=True)   # c9+c10
        a=a.resize((int(a.width*1.15),int(a.height*1.15)),Image.LANCZOS)
        b=b.resize((int(b.width*1.05),int(b.height*1.05)),Image.LANCZOS)
        a.save(f'ST-a{pair[0]}-{pair[1]}.png'); b.save(f'CU-a{pair[0]}-{pair[1]}.png')
