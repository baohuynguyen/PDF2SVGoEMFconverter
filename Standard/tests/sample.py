from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.figure import Figure
import numpy as np
with PdfPages("tests/Mạch RLC.pdf") as pdf:
    for k in (1,2):
        f=Figure(figsize=(4+k,3))
        ax=f.add_axes([.2,.25,.67,.5])
        x=np.linspace(0,2*np.pi,300)
        ax.plot(x,np.sin(k*x),lw=.55)
        ax.axhline(0,ls="--",lw=.4,color="black")
        ax.set_title(r"$i_%d(t)=I_m\sin(%d\omega t)$"%(k,k))
        ax.set_xlabel("t (s)")
        pdf.savefig(f,transparent=True)
