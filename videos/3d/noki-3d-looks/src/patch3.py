p='src/looks.py'; s=open(p).read()
s=s.replace("size=0.8, power=%g, color=(0.80, 0.90, 1))","size=0.8, power=%g, color=(0.90, 0.95, 1))").replace("world(color=(0.75, 0.85, 0.95)","world(color=(0.86, 0.91, 0.96)")
s=s.replace("black=(38, 38, 44), white=(244, 238, 226)","black=(27, 27, 32), white=(248, 242, 230)").replace("clay((0.17, 0.17, 0.195)","clay((0.105, 0.105, 0.125)")
s=s.replace('bump_tex="clay_bump.png", bump=0.5','bump_tex="clay_bump.png", bump=2.2').replace("scale=120, bump=0.035, dirt=0.15)","scale=110, bump=0.10, dirt=0.15)")
s=s.replace("amb=.25) + out(384))","amb=.2) + out(384))")
a=s.index("+ EYES + studio(bg='#5E94B8'"); b=s.index("\n",a)
s=s[:a]+"""+ EYES + SNOWFIELD + out(64, extra=', exposure=0.35'), gpu=False)"""+s[b:]
s=s.replace("def out(spp","""SNOWFIELD = '''
drift = terrain(5, 5, 0.075, res=160, seed=11, octaves=4, scale=0.75, flat=(0, 0, 0.16)) | move(0, 0, -0.004) | mat("snow", color=(0.90, 0.93, 0.97), roughness=0.75, subsurface=0.4, sss_radius=0.012, shader="noise", color2=(0.86, 0.90, 0.96), scale=240, bump=0.10)
light("area", at=(-0.80, -0.95, 0.80), look=(0, 0, 0.2), size=0.5, power=17, color=(1, 0.93, 0.84))
light("area", at=(0.75, 0.70, 0.42), look=(0, 0, 0.2), size=0.30, power=46, color=(1, 0.66, 0.34))
light("area", at=(-0.70, 0.62, 0.60), look=(0, 0, 0.2), size=0.35, power=20, color=(0.55, 0.75, 1))
world(top=(0.10, 0.22, 0.42), horizon=(0.86, 0.62, 0.52), bottom=(0.6, 0.65, 0.75), strength=0.55)
snow(amount=0.5, size=0.6)
camera((0.16, -1.42, 0.24), (0.0, 0, 0.212), fov=21, aperture=0.012)
'''
def out(spp""",1)
open(p,'w',newline='\n').write(s)
