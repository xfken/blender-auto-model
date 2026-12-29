import numpy as np, math
from math import sin,cos,pi
from functools import lru_cache
def ease(v):
 v=max(0.,min(1.,v));return v*v*(3-2*v)
def P(start,end):
 return ease((T-start)/(end-start))
def mix(a,b,u):return np.asarray(a)*(1-u)+np.asarray(b)*u
class Mesh:
 def __init__(self,name,v,f,shade=.64):
  self.name=name;self.v=np.asarray(v,dtype='f');self.f=[tuple(map(int,face)) for face in f];self.shade=shade
  self.sel=set();self.selF=[];self.focus=[];self.loops=[];self.preview=[]
  objects.append(self)
 def select(self,indices,face=False):
  self.sel.update(map(int,indices))
  if face:self.selF=[k for k,f in enumerate(self.f) if set(f)<=self.sel]
 def ring(self,i):
  return np.arange(i%self.nr*self.n,(i%self.nr+1)*self.n)
 def mark(self,i,face=False):
  self.select(self.ring(i),face)
 def previewloop(self,i,j,u):
  self.preview.append(mix(self.v[self.ring(i)],self.v[self.ring(j)],u))
def circle(x,y,z,r,n=24,plane='z'):
 theta=np.arange(n)*2*pi/n
 if plane=='z':return np.c_[x+r*np.cos(theta),y+r*np.sin(theta),np.full(n,z)]
 return np.c_[x+r*np.cos(theta),np.full(n,y),z+r*np.sin(theta)]
def rect(x,y,z,w,h,r=.001,n=3,side=3,plane='z'):
 # clockwise around the visible cross section
 a=np.arange(4)[:,None]*pi/2+np.linspace(0,pi/2,n+1)[None,:]
 r=max(.001,min(r,w*.498,h*.498))
 c=np.array([[1,1],[-1,1],[-1,-1],[1,-1]])[:,None,:]*[w/2-r,h/2-r]
 arcs=c+r*np.stack([np.cos(a),np.sin(a)],-1)
 ends=arcs[:,-1:];starts=np.roll(arcs[:,:1],-1,axis=0)
 q=np.arange(1,side)[None,:,None]/side
 v=np.concatenate([arcs,ends*(1-q)+starts*q],axis=1).reshape(-1,2)
 if plane=='z':return np.c_[v[:,0]+x,v[:,1]+y,np.full(len(v),z)]
 return np.c_[v[:,0]+x,np.full(len(v),y),v[:,1]+z]
def loft(name,rings,shade=.64,cap=True):
 n=len(rings[0]);m=len(rings);f=[]
 for j in range(m-1):
  for i in range(n):
   a=j*n+i;b=j*n+(i+1)%n;f.append((a,b,b+n,a+n))
 if cap:f.extend([tuple(range(n-1,-1,-1)),tuple(range(n*(m-1),n*m))])
 o=Mesh(name,np.vstack(rings),f,shade);o.n=n;o.nr=m
 return o
def body():
 p=P(.16,1.04); ext=P(1.17,2.39);bev=P(3.72,4.83);z0=-21
 W=28+17.2*p;D=28+7.2*p
 z=7+max(.01,48*ext)
 def ring(zz,inset=0):
  if T<3.72:
   x=W/2;y=D/2
   return np.array([[x,-y,zz],[x,y,zz],[-x,y,zz],[-x,-y,zz]])+[46.1,0,0]
  return rect(46.1,0,zz,W-2*inset,D-2*inset,5.2*bev+.03-inset*.68,3,4)
 zz=[z0,7] if T<=1.17 else [z0,7,z]
 if T>=2.98:
  q=P(3,3.59);zz=[z0,7]+[7+48*(k/4+.127*q) for k in [1,2,3]]+[55]
 if T<3.72:rings=[ring(v) for v in zz]
 else:
  h=max(.02,2.25*bev)
  rings=[ring(z0,h),ring(z0+h*.25,h*.35),ring(z0+h)]+[ring(v) for v in zz[1:-1]]+[ring(z-h),ring(z-h*.25,h*.35),ring(z,h)]
 o=loft('Camera.Body',rings,.63)
 if T<1.17:o.select(range(len(o.v)),True)
 elif T<2.45:o.mark(-1,True)
 elif T<2.98:
  for k in range(1,4):o.previewloop(1,2,k/4)
 elif T<3.72:
  for k in [2,3,4]:o.mark(k)
 elif T<4.95:
  o.select([i for i in range(len(o.v)) if i%7<4],True)
 if T<4.94:return
 # Lower housing: extrude supporting rings, then taper the last ones.
 stages=[(-21,46,44,32,4),(-24,46,44,32,4),(-27,45,46,31,4),(-36,44,49,31,5),(-40,42,53,31,6),(-47,40,59,32,7),(-58,40,59,32,8),(-67,40,57,31,9),(-76,40,51,29,10),(-83,40,36,25,10),(-86,40,20,19,8),(-87,40,12,12,5)]
 reach=P(4.94,6.29)*(len(stages)-1)
 r=[]
 for j,v in enumerate(stages):
  if j>int(reach)+1:break
  zz,x,w,h,b=mix(stages[max(j-1,0)],v,max(.005,min(1,1+reach-j)))
  r.append(rect(x,2,zz,w,h,b,3,4))
 o=loft('Battery.Shell',r,.61)
 if T<6.32:o.mark(-1,True)
def grip():
 if T<6.32:return
 e=P(6.32,7.95);g=P(8.92,10.61);b=P(10.62,11.55)
 # Continuous quad grid across front, back and radial bevel strips.
 rows=np.array([-30,-25,-20,-13,-5,4,14,24,36,49,58,62],float)
 left=np.array([-65,-72,-74.5,-73,-68,-62,-56,-49,-47,-47,-47,-44])
 zs=np.array([-43,-38,-31,-22,-11,0,13,25,36,49,57,62])
 cols=np.array([0,.085,.18,.28,.38,.485,.597,.71,.82,.915,1.])
 u=cols[None,:];v=rows[:,None]
 X=23.8-(1-u)*(70.8+( -47-left[:,None])*g)*(.015+.985*e)
 Z=v+g*(zs-rows)[:,None]+0*u
 Z+=g*np.array([0,2.5,8.3,11,9.7,10,12,7.5,2,1,2])[None,:]*np.maximum(0,1-(v+30)/54)
 Z+=g*np.array([1.5,4,5,5,2,0,0,0,0,0,0])[None,:]*np.maximum(0,1-(62-v)/16)
 Y=np.full_like(X,-13.65)-g*1.4*(1-u)
 back=14.4+g*10*(1-u)**2*np.exp(-((v+17)/24)**2)
 if T<7.6:
  factor=.8+.2*P(6.32,7.3)
  Z=Z*factor+5*(1-P(6.32,7.3))
 choose=[0,5,8,11] if T<8.5 else list(range(len(rows)))
 if T<8.5:cc=[0,3,5,7,10]
 else:cc=list(range(len(cols)))
 sub=lambda x:x[choose][:,cc]
 X,Y,Z,back=map(sub,(X,Y,Z,back))
 nr,nc=X.shape;num=nr*nc
 ids=np.arange(num).reshape(nr,nc)
 border=np.r_[ids[0,:-1],ids[:-1,-1],ids[-1,::-1][:-1],ids[::-1,0][:-1]]
 front=np.stack([X,Y,Z],-1).reshape(-1,3)
 rear=np.stack([X,back,Z],-1).reshape(-1,3)
 vs=[front,rear];f=[]
 for j in range(nr-1):
  for i in range(nc-1):
   a=j*nc+i;face=[a,a+1,a+1+nc,a+nc];f+=[face,[z+num for z in face[::-1]]]
 tangent=front[np.roll(border,-1)][:,[0,2]]-front[np.roll(border,1)][:,[0,2]]
 inward=tangent[:,::-1]*[-1,1]/np.maximum(.01,np.linalg.norm(tangent,axis=1))[:,None]
 ind=2*num;prev=border
 if T>=10.62:
  for side,off,amt in [(0,0,1),(.024,0,.46),(.073,0,.1),(.135,0,0),(.5,0,0),(.865,0,0),(.927,0,.1),(.976,0,.46),(1,0,1)]:
   if side in (0,1):
    mesh=front if side==0 else rear
    mesh[border[:,None],[0,2]]+=inward*(b*2.15+.008)
    if side==1:continue
    continue
   loop=mix(front[border],rear[border],side)
   loop[:,[0,2]]=np.stack([X.ravel()[border],Z.ravel()[border]],-1)+inward*amt*(b*2.15+.008)
   vs.append(loop)
  for j in [1,2,3,5,6,7]:
   vloop=vs[j+1];part=(.024,.073,.135,.5,.865,.927,.976)[j-1]
   vloop[:,1]=mix(front[border,1],rear[border,1],part)
 else:
  vs.extend([mix(front[border],rear[border],e) for e in [.25,.5,.75]])
 for ring in vs[2:]+[None]:
  now=ind+np.arange(len(border)) if ring is not None else border+num
  f+=list(zip(prev,now,np.roll(now,-1),np.roll(prev,-1)))
  prev=now;ind+=len(border)
 o=Mesh('Grip.Cage',np.vstack(vs),f,.73)
 if T<7.96:
  o.select(ids[:,0]);o.select(ids[:,0]+num)
  o.select([2*num+j*len(border)+i for j in range(3) for i,u in enumerate(border) if u%nc==0],True)
 elif T<8.5:
  for j in range(nr-1):
   for r in [[.18,.38,.59,.78],[.37,.7],[.52,.84]][j]:o.preview.append(mix(front[ids[j]],front[ids[j+1]],r))
  for j in range(nc-1):
   for u in ([[.304,.643],[.48],[.51],[.4,.71]][j]):o.preview.append(mix(front[ids[:,j]],front[ids[:,j+1]],u))
 elif T<8.92:
  for j in [1,3,5,7,9]:o.select(ids[j])
 elif T<10.62:
  o.select(ids[:6,:3].flatten(),True);o.focus=front[ids[:6,:3].flatten()]
 elif T<11.58:
  o.select(border);o.select(range(2*num,2*num+2*len(border)),True)
def screen():
 if T<11.58:return
 y=-14.15-3.1*P(11.59,12.32)
 rings=[rect(-4.8,-13.1,21.25,56,63,2.2,2,4,'y'),rect(-4.8,y,21.25,56,63,2.2,2,4,'y')]
 if T>=12.33:
  u=max(.001,P(12.33,13.28));v=max(.023,P(13.35,14.35))
  for k in [.21,1.]:
   r=k*u;rings.append(rect(-4.8+2.84*r,y,21.25+6.48*r,56-16.5*r,63-31*r,2.2-1.6*r,2,4,'y'))
  if T>=13.35:
   for dx,d in [(.24,.27),(.26,1.)]:
    rings.append(rect(-1.96,y+2.11*v*d,27.73,39.5-dx,32-dx,.6,2,4,'y'))
 o=loft('LCD.Frame',rings,.55)
 if T<14.48:o.mark(-1,True)
def disk(name,x,y,z,profile,n,shade,active=True):
 o=loft(name,[circle(x,y-depth,z,r,n,'y') for r,depth in profile],shade)
 if active:o.mark(-1,True)
 return o
def controls():
 if T<14.48:return
 s=max(.047,P(14.48,15.29));h=max(.01,P(14.81,15.63))
 disk('Pad.Base',-27.82,-14.6,-8.1,[(r*s,d*h) for r,d in [(21,0),(21,2.4),(20.7,3.7),(19.5,4.6),(18,4.8),(17,5.15)]],24,.58,T<15.56)
 if T>=15.56:
  a=4.25;b=a+.18+8.04*P(15.56,16.49)
  p=np.array([[-a,-b],[a,-b],[a,-a],[b,-a],[b,a],[a,a],[a,b],[-a,b],[-a,a],[-b,a],[-b,-a],[-a,-a]])
  r=[];d=.05+3.26*P(16.48,17.21)
  for scale,depth in [(1,0),(1,.7),(.978,.925),(.925,1)]:
   r.append(np.c_[-27.82+scale*p[:,0],np.full(12,-19.78-depth*d),-8.1+scale*p[:,1]])
  o=loft('D-Pad.Cross',r,.58,False)
  for face in [[0,1,2,11],[2,3,4,5],[5,6,7,8],[8,9,10,11],[2,5,8,11]]:
   o.f.append(tuple(i+36 for i in face));o.f.append(tuple(face[::-1]))
  if T<16.49:
   for i in [0,1,3,4,6,7,9,10]:o.select([i,i+12,i+24,i+36],True)
  elif T<17.28:o.mark(-1,True)
 if T>=17.28:
  for j,x in enumerate([-1.7,12.4]):
   v=max(.015,P(17.28,18.08));r=[]
   for k,d in [(1,0),(1,2.73),(.83,3.36)]:
    loop=rect(x,-15.55-d*v,1.35,(9.6-2.6*j)*k,12*k,1.9,2,2,'y')
    loop[:,2]-=(loop[:,0]-x)*.29*v
    r.append(loop)
   o=loft('Switch.'+str(j+1),r,.59)
   if T<18.16:o.mark(-1,True)
 if T>=18.16:
  # draw four circular face loops, inset and pull out the caps
  for j,(x,z) in enumerate([(42,-35.4),(42,-58.9),(54.3,-47.2),(29.7,-47.2)]):
   v=max(.02,P(18.16,18.8));h=max(.002,P(18.92,20.01))
   p=[(8.4*v,0),(8.4*v,1.08),(7.86*v,1.57),(5.68*v,1.57)]
   if T>18.92:p+=[(5.68,1.57+4*h),(5.36,1.57+4.79*h),(4.62,1.57+5.2*h)]
   disk('Button.'+str(j+1),x,-14,z,p,16,.63,T<20.14)
def lens():
 if T<20.14:return
 d=max(.001,P(20.14,20.92));r=19.4*(.25+.75*d)
 profile=[(r,54.95),(r,55+4.9*d)]
 if T>=20.93:
  e=max(.001,P(20.93,22.33))
  for z in [62,72,79,87.3]:profile.append((r,59.9+e*(z-59.9)))
 if T>=22.34:
  u=P(22.34,23.32);profile=profile[:2]+[(18.9,61),(18.9+1.4*u,62),(18.9+1.4*u,71),(18.9,72),(18.9-2*u,73),(18.9-2*u,78),(19.4,79),(19.4+u*.63,80),(19.4+u*.63,86),(19.4,87.3)]
 if T>=23.33:
  s=max(.001,P(23.33,24.42))
  for k in [.27,1]:profile.append((19.4-k*8.85*s,87.3))
 if T>=24.43:
  u=max(.001,P(24.43,25.51));profile.extend([(10.55,87.3-1.3*u),(9.8,87.3-3*u),(9.6,87.3-6.1*u)])
 o=loft('Lens.Barrel',[circle(44,0,z,r,32) for r,z in profile],.59)
 if 22.34<=T<23.33:
  for j in [3,4,6,7,9,10]:o.mark(j,True)
 elif T<25.73:o.mark(-1,True)
def build(t):
 global T,objects
 T=t;objects=[]
 body();grip();screen();controls();lens()
 return objects

