"""Product picture of the finished attachment from several angles."""
from build_noflip import *
import vtk, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from vtk.util.numpy_support import vtk_to_numpy
STEEL, ALU, FOAM, BOLT, SWIV = (.36,.39,.43), (.80,.81,.83), (.075,.075,.085), (.16,.16,.17), (.72,.60,.28)
def col(k): return FOAM if k=="pad" else BOLT if "head" in k else ALU
L = cq.importers.importStep(f"{ROOT}/sendcutsend/combo_SC_bracket_left.step")      # the real order file
P_ = [(L,STEEL),(mir(L),STEEL),(hub(),SWIV)]
for k,s in side().items(): P_ += [(s,col(k)),(mir(s),col(k))]
def actor(s,c):
    v,t = s.val().tessellate(.08,.12); p = vtk.vtkPoints(); [p.InsertNextPoint(*q.toTuple()) for q in v]; ca = vtk.vtkCellArray()
    for a in t: ca.InsertNextCell(3); [ca.InsertCellPoint(i) for i in a]
    pd = vtk.vtkPolyData(); pd.SetPoints(p); pd.SetPolys(ca); n = vtk.vtkPolyDataNormals(); n.SetInputData(pd); n.SetFeatureAngle(30); n.SplittingOn()
    m = vtk.vtkPolyDataMapper(); m.SetInputConnection(n.GetOutputPort()); a = vtk.vtkActor(); a.SetMapper(m); q = a.GetProperty()
    q.SetColor(*c); q.SetAmbient(.25); q.SetDiffuse(.8); q.SetSpecular(.12 if c is FOAM else .45); q.SetSpecularPower(12 if c is FOAM else 35); return a
ACT = [actor(*x) for x in P_]
def shot(d, up, size, zoom=1.):
    r = vtk.vtkRenderer(); r.SetBackground(1,1,1); [r.AddActor(a) for a in ACT]
    lk = vtk.vtkLightKit(); lk.SetKeyLightIntensity(.95); lk.SetKeyToFillRatio(2.2); lk.AddLightsToRenderer(r)
    w = vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetMultiSamples(8); w.SetSize(*size); w.AddRenderer(r)
    c = r.GetActiveCamera(); c.ParallelProjectionOn(); c.SetFocalPoint(0,0,0); c.SetPosition(*[1000*x for x in d]); c.SetViewUp(*up); r.ResetCamera()
    # fit tightly: project all bounds corners onto the screen axes
    f = -np.array(d,float); f /= np.linalg.norm(f); x = np.cross(f,up); x /= np.linalg.norm(x); y = np.cross(x,f)
    pts = np.concatenate([vtk_to_numpy(a.GetMapper().GetInput().GetPoints().GetData()) for a in ACT if a.GetMapper().Update() is None]); X,Y = pts@x, pts@y
    c_ = x*(X.min()+X.max())/2 + y*(Y.min()+Y.max())/2 + f*(pts@f).mean(); c.SetFocalPoint(*c_); c.SetPosition(*(c_-f*2000))
    c.SetParallelScale(max(np.ptp(Y)/2, np.ptp(X)/2*size[1]/size[0])*1.06/zoom); r.ResetCameraClippingRange(); w.Render()
    g = vtk.vtkWindowToImageFilter(); g.SetInput(w); g.ReadFrontBufferOff(); g.Update(); im = g.GetOutput(); W_,H_,_ = im.GetDimensions()
    return vtk_to_numpy(im.GetPointData().GetScalars()).reshape(H_,W_,-1)[::-1,:,:3]
if __name__ == "__main__":
    U = (0,1,0); fig = plt.figure(figsize=(18,15),facecolor="white"); g = fig.add_gridspec(3,3,height_ratios=[1.75,1,1],left=.015,right=.985,top=.94,bottom=.02,hspace=.1,wspace=.03)
    V = [(g[0,:],"",(.75,.62,.8),(2700,1200)),(g[1,0],"Pad end",(-.85,.5,.55),(1100,700)),(g[1,1],"Hammer handle end",(.95,.35,.3),(1100,700)),(g[1,2],"From below",(.6,-.75,.6),(1100,700)),
         (g[2,0],"Side",(0,0,1),(1100,700)),(g[2,1],"Top",(0,1,0),(1100,700)),(g[2,2],"Front",(1,0,0),(1100,700))]
    for s,n,d,z in V:
        a = fig.add_subplot(s); a.imshow(shot(d, (-1,0,0) if n=="Top" else U, z)); a.axis("off"); a.set_title(n,fontsize=17,color="#333")
    fig.suptitle("combo_SC: supination + hammer curl attachment",fontsize=25,fontweight="bold",color="#1f1f1e",y=.98)
    fig.savefig(f"{ROOT}/previews/product/final_product.png",dpi=110)
