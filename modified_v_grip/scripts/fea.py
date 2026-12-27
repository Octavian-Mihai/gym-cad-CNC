"""Linear FE of one hinge side (plates, washer, pivot, pin and handle stub fused = bonded joints).
usage: python fea.py export VARIANT DIR        (cadquery env)
       python fea.py solve DIR/file.step FY    (env with gmsh, scikit-fem)
500 N per hand along the cable, applied at the grip centre; clamped at the hub square and bolt face."""
import sys, os
if sys.argv[1]=="export":
    sys.argv=[sys.argv[0],sys.argv[2],sys.argv[3]]; from hinge import *
    for inc in FB:
        h=hardware(inc); d=dvec(inc); P=tuple(C[0]*(i==0)+C[1]*(i==2)+OFF*d[i] for i in range(3))
        s=base().union(place(arm_local(),inc)).union(h["washer"])
        s=s.union(cyl((C[0],YM-T,C[1]),(0,1,0),PIV/2,2*T+GAP))
        a=math.radians(FB[inc]); s=s.union(cyl((C[0]+RIN*math.cos(a),YM-T,C[1]+RIN*math.sin(a)),(0,1,0),PIN/2,2*T+GAP))
        s=s.union(cyl(tuple(P[i]-T*d[i] for i in range(3)),d,HBOLT/2,T)).union(cyl(P,d,HD/2,L/2+10))
        assert s.solids().size()==1
        cq.exporters.export(s,f"{sys.argv[2]}/{VAR}_{inc}.step")
        open(f"{sys.argv[2]}/{VAR}_{inc}.txt","w").write(f"{P[0]} {P[2]} {d[0]} {d[2]} {L/2} {XI} {T} {SQ}")
else:
    import numpy as np, gmsh, time
    from skfem import *; from skfem.models.elasticity import linear_elasticity, lame_parameters, linear_stress
    from skfem.helpers import sym_grad
    from scipy.sparse.linalg import cg, LinearOperator, spilu
    f=sys.argv[2]; FY=float(sys.argv[3]); h=float(sys.argv[4]) if len(sys.argv)>4 else 3.0
    Px,Pz,dx,dz,Lg,XI,T,SQ=map(float,open(f[:-4]+"txt").read().split())
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal",0); gmsh.option.setNumber("General.NumThreads",2)
    gmsh.model.occ.importShapes(f); gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax",h); gmsh.option.setNumber("Mesh.MeshSizeMin",h/3); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature",12)
    gmsh.model.mesh.generate(3)
    tag,x,_=gmsh.model.mesh.getNodes(); x=x.reshape(-1,3); idx=np.zeros(int(tag.max())+1,int); idx[tag.astype(int)]=np.arange(len(tag))
    el=idx[gmsh.model.mesh.getElementsByType(4)[1].astype(int)].reshape(-1,4); gmsh.finalize()
    u,inv=np.unique(el,return_inverse=True); m=MeshTet(x[u].T,inv.reshape(-1,4).T)
    B=Basis(m,ElementVector(ElementTetP2()),intorder=2); la,mu=lame_parameters(205000.,.29)
    K=linear_elasticity(la,mu).assemble(B)
    X=B.doflocs; g=.05
    r=np.hypot(X[1],X[2]); insq=(abs(X[1])<SQ/2+g)&(abs(X[2])<SQ/2+g)
    face=((abs(X[0]-XI)<g)|(abs(X[0]-XI-T)<g))&(r<10)
    D=np.where((X[0]<XI+T+g)&(insq|face))[0]
    s=(X[0]-Px)*dx+(X[2]-Pz)*dz; rad=np.sqrt((X[0]-Px-s*dx)**2+X[1]**2+(X[2]-Pz-s*dz)**2)
    comp=np.zeros(B.N,int); comp[B.nodal_dofs[2]]=1; comp[B.edge_dofs[2]]=1
    L_=np.where((abs(s-Lg)<8)&(rad>15.9)&(comp==1)&(s>0))[0]
    F=np.zeros(B.N); F[L_]=-500./len(L_)
    from scipy.sparse.linalg import spsolve
    A,b,_,I=condense(K,F,D=D); t=time.time()
    dg=1/np.sqrt(A.diagonal()); import scipy.sparse as sp
    S=sp.diags(dg)@A@sp.diags(dg); it=[0]
    y,info=cg(S,dg*b,rtol=1e-7,maxiter=20000,callback=lambda _:it.__setitem__(0,it[0]+1)); assert info==0
    U=np.zeros(B.N); U[I]=dg*y
    R=(K@U)[D]; w=B.interpolate(U); G=np.array(w.grad); e=(G+G.transpose(1,0,2,3))/2; tr=e[0,0]+e[1,1]+e[2,2]
    sig=2*mu*e; [sig.__setitem__((i,i),sig[i,i]+la*tr) for i in range(3)]
    dv=sig-np.eye(3)[:,:,None,None]*(sig[0,0]+sig[1,1]+sig[2,2])/3; vm=np.sqrt(1.5*(dv**2).sum((0,1))).mean(1)
    c=m.p[:,m.t].mean(1); sc=(c[0]-Px)*dx+(c[2]-Pz)*dz
    hubz=(np.hypot(c[1],c[2])<13)&(c[0]<XI+T+.1); stub=sc>-1.5
    k=np.where(~hubz&~stub)[0]; k=k[np.argsort(-vm[k])]
    vol=abs(np.linalg.det(m.p[:,m.t[1:]].transpose(2,0,1)-m.p[:,m.t[0]].T[:,:,None]))/6
    cum=np.cumsum(vol[k]); p=k[np.searchsorted(cum,10.)]       # ignore the hottest 10 mm3 (sharp corners)
    top=k[0]; tip=U[L_].mean(); ok=~hubz&~stub
    print(f"{os.path.basename(f)} tets {len(el)} it {it[0]} | peak {vm[top]:.0f} at {np.round(c[:,top],0)} | excluding hottest 10 mm3: {vm[p]:.0f} MPa at {np.round(c[:,p],0)} SF {FY/vm[p]:.2f} | hub zone p99.5 {np.percentile(vm[hubz],99.5):.0f} | grip sag {-tip:.2f} mm")
