# Writes the largest stream (the cabinet of files) from an .msi without running the installer:
#   py -3 tools/msiunpack.py foodfiles.msi main.cab
import sys,struct
d=open(sys.argv[1],'rb').read()
ss=1<<struct.unpack('<H',d[30:32])[0]
nfat,dir0=struct.unpack('<I',d[44:48])[0],struct.unpack('<i',d[48:52])[0]
difat0,ndifat=struct.unpack('<i',d[68:72])[0],struct.unpack('<I',d[72:76])[0]
sec=lambda n:d[(n+1)*ss:(n+2)*ss]
difat=list(struct.unpack('<109i',d[76:76+436]))
s=difat0
for _ in range(ndifat):
    b=sec(s);v=struct.unpack('<%di'%(ss//4),b);difat+=v[:-1];s=v[-1]
fat=[]
for f in difat[:nfat]:
    if f>=0:fat+=struct.unpack('<%di'%(ss//4),sec(f))
def chain(s):
    out=[]
    while s>=0 and len(out)<10**7:out.append(s);s=fat[s]
    return out
dd=b''.join(sec(x) for x in chain(dir0))
ents=[]
for i in range(len(dd)//128):
    e=dd[i*128:(i+1)*128];t=e[66]
    if t==2:
        st,sz=struct.unpack('<iQ',e[116:128])
        ents.append((sz,st,i))
ents.sort(reverse=True);print(ents[:5])
sz,st,_=ents[0]
data=b''.join(sec(x) for x in chain(st))[:sz]
print(data[:4]);open(sys.argv[2],'wb').write(data)
