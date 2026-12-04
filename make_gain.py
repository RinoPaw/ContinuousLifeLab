from pathlib import Path
p=Path("sparse_lab.py")
s=p.read_text().replace("self.k=k","self.k=k;self.scale=np.sqrt(N/k)")
s=s.replace("return z*mask(z,self.k)","return z*mask(z,self.k)*self.scale")
s=s.replace("self.h=raw*m","self.h=raw*m*self.scale")
s=s.replace("dz=dh*m*(1-h*h)","dz=dh*m*self.scale*(1-(h/self.scale)**2)")
s=s.replace("z=raw*m\n","z=raw*m*b.scale\n")
Path("sparse_gain_lab.py").write_text(s)
