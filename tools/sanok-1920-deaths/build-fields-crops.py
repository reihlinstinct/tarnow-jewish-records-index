# rebuild the per-act field crops for Sanok 1920 deaths, unit 60/424/0/-/10, scans 094-101 (acts 81-112)
# run from a dir holding 094.jpg .. 101.jpg (natives 3500x2883)
from PIL import Image
tops={94:[400,985,1540,2065],95:[405,990,1548,2090],96:[388,980,1536,2074],97:[410,996,1552,2092],
      98:[402,980,1536,2060],99:[404,984,1540,2080],100:[430,940,1495,2020],101:[430,940,1495,2020]}
bott={94:[985,1540,2065,2600],95:[990,1548,2090,2620],96:[980,1536,2074,2620],97:[996,1552,2092,2620],
      98:[980,1536,2060,2600],99:[984,1540,2080,2600],100:[940,1495,2020,2525],101:[940,1495,2020,2525]}
acts={94:[81,82,83,84],95:[85,86,87,88],96:[89,90,91,92],97:[93,94,95,96],
      98:[97,98,99,100],99:[101,102,103,104],100:[105,106,107,108],101:[109,110,111,112]}
def crop(scan,r,box,scale,rot):
    im=Image.open(f'{scan:03d}.jpg')
    c=im.crop(box)
    if rot: c=c.rotate(rot,expand=True)
    return c.resize((int(c.width*scale),int(c.height*scale)),Image.LANCZOS)
for scan,alist in acts.items():
    for r,a in enumerate(alist):
        y0,y1=tops[scan][r],bott[scan][r]
        # sex+age+stan, rotated -90 (columns 6,7,8 are written rotated)
        crop(scan,r,(1820,y0-10,2560,y1+10),2.6,-90).save(f'R{a}-sexage.png')
        # stan bands alone, rotated -90
        crop(scan,r,(2290,y0-6,2600,y1+6),3.0,-90).save(f'B{a}-stan.png')
        # cause + remarks, UPRIGHT (columns 9 and 10 are written upright)
        crop(scan,r,(2560,y0-10,3470,y1+10),2.2,None).save(f'K{a}-cause.png')
