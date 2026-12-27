import cadquery as cq, vtk, sys
def png(parts,out,views,size=(700,600),scale=None,focal=(0,0,0)):
    """parts: [(shape,color,opacity)]"""
    rw=vtk.vtkRenderWindow(); rw.SetOffScreenRendering(1); rw.SetMultiSamples(8)
    n=len(views); rw.SetSize(size[0]*n,size[1])
    for i,(d,up) in enumerate(views):
        r=vtk.vtkRenderer(); r.SetViewport(i/n,0,(i+1)/n,1); r.SetBackground(1,1,1); rw.AddRenderer(r)
        for s,c,o in parts:
            v,t=s.tessellate(.1,.2)
            p=vtk.vtkPoints(); [p.InsertNextPoint(*q.toTuple()) for q in v]
            ca=vtk.vtkCellArray()
            for a in t:
                ca.InsertNextCell(3); [ca.InsertCellPoint(k) for k in a]
            pd=vtk.vtkPolyData(); pd.SetPoints(p); pd.SetPolys(ca)
            nf=vtk.vtkPolyDataNormals(); nf.SetInputData(pd); nf.SetFeatureAngle(25); nf.SplittingOn()
            m=vtk.vtkPolyDataMapper(); m.SetInputConnection(nf.GetOutputPort())
            a=vtk.vtkActor(); a.SetMapper(m); a.GetProperty().SetColor(*c); a.GetProperty().SetOpacity(o); a.GetProperty().SetSpecular(.3); r.AddActor(a)
        r.ResetCamera(); cam=r.GetActiveCamera(); f=cam.GetFocalPoint(); D=cam.GetDistance()
        cam.SetPosition(*[f[k]+d[k]*D for k in range(3)]); cam.SetViewUp(*up); cam.ParallelProjectionOn(); r.ResetCamera(); cam.Zoom(1.3)
        if scale:   # fixed scale: half the view height in mm, so separate images compare 1:1
            cam.SetFocalPoint(*focal); cam.SetPosition(*[focal[k]+d[k]*2000 for k in range(3)]); cam.SetParallelScale(scale)
        r.ResetCameraClippingRange()
    rw.Render(); w=vtk.vtkWindowToImageFilter(); w.SetInput(rw); w.ReadFrontBufferOff()
    q=vtk.vtkPNGWriter(); q.SetFileName(out); q.SetInputConnection(w.GetOutputPort()); q.Write()
V=[((0,0,1),(0,1,0)),((0,-1,0),(0,0,1)),((.6,-.7,.6),(0,0,1))]
if __name__=="__main__":
    for f,o in zip(sys.argv[1::2],sys.argv[2::2]):
        png([(cq.importers.importStep(f).val(),(.45,.55,.7),1)],o,V)
