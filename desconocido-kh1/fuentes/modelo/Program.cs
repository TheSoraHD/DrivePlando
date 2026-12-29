using System.Numerics; using System.Text.Json; using System.Drawing;
using OpenKh.Kh2; using OpenKh.Kh2.Models; using OpenKh.Kh2.Models.VIF; using OpenKh.Imaging;
var a = args;
if (a[0] == "ref") {
    foreach (var f in a.Skip(1)) { using var s = File.OpenRead(f); var bar = Bar.Read(s); Console.WriteLine($"{f} {bar.Motionset}"); int i=0,c=0;
        foreach (var e in bar) { i++; if (e.Stream.Length==0||e.Type!=Bar.EntryType.Anb||c++>14) continue; var an=Bar.Read(e.Stream); var ms=an[0].Stream; var b=new byte[ms.Length]; ms.Position=0; ms.Read(b); 
            if (Motion.isInterpolated(new MemoryStream(b))) { var m=new Motion.InterpolatedMotion(new MemoryStream(b)); var h=m.InterpolatedMotionHeader; Console.WriteLine($"{i-1} {e.Name} sub{m.MotionHeader.SubType} fc{h.FrameCount} {h.FrameData.FrameStart}/{h.FrameData.FrameEnd}/{h.FrameData.FramesPerSecond}/{h.FrameData.FrameReturn} keys{m.FCurveKeys.Count} jf[{string.Join(",",m.Joints.Select(j=>j.Flags).Distinct())}] trans {string.Join(",",new[]{m.RootPosition.NotUnit}.Concat(m.RootPosition.FCurveId))} iv{m.FCurvesInverse.Count} ik{m.IKHelpers.Count} trig{an.Count} jids {string.Join(",",m.Joints.Take(5).Select(j=>j.JointId))}");} } }
    foreach (var f in a.Skip(1)) { using var s = File.OpenRead(f); var bar = Bar.Read(s); foreach (var ix in new[]{0,202,205,207,211,152,34}) { if (ix>=bar.Count||bar[ix].Stream.Length==0) continue; var ms=Bar.Read(bar[ix].Stream)[0].Stream; var b=new byte[ms.Length]; ms.Position=0; ms.Read(b); var m=new Motion.InterpolatedMotion(new MemoryStream(b)); var h=m.InterpolatedMotionHeader;
      Console.WriteLine($"{ix} time {m.KeyTimes.First()}..{m.KeyTimes.Last()} n{m.KeyTimes.Count} end {h.FrameData.FrameEnd} fc{h.FrameCount} fwd {m.FCurvesForward.Count} inv {m.FCurvesInverse.Count} bones {h.BoneCount}/{h.TotalBoneCount} bb {h.BoundingBox.BoundingBoxMinY}..{h.BoundingBox.BoundingBoxMaxY} root T {m.RootPosition.TranslateX},{m.RootPosition.TranslateY},{m.RootPosition.TranslateZ} R {m.RootPosition.RotateX},{m.RootPosition.RotateY},{m.RootPosition.RotateZ}");
      for(int c=0;c<9;c++){int id=m.RootPosition.FCurveId[c]; if(id<0)continue; var q=id<m.FCurvesForward.Count?m.FCurvesForward[id]:m.FCurvesInverse[id-m.FCurvesForward.Count]; Console.WriteLine($"   ch{c} curve{id} joint{q.JointId} chan{q.Channel} keys{q.KeyCount} v {m.KeyValues[(ushort)m.FCurveKeys[(ushort)q.KeyStartId].ValueId]}..{m.KeyValues[(ushort)m.FCurveKeys[(ushort)q.KeyStartId+q.KeyCount-1].ValueId]}");} 
      Console.WriteLine("   root poses "+string.Join(";",m.InitialPoses.Where(p=>p.BoneId==0).Select(p=>$"{p.Channel}={p.Value:0.##}"))+"  root curves "+string.Join(";",m.FCurvesForward.Where(p=>p.JointId==0).Select(p=>$"{p.Channel}"))+" max ks "+m.FCurvesForward.Max(p=>(int)p.KeyStartId)); } }
    return; }
if (a[0]=="check") { // re-read the written files and pose the mesh from them alone
  var mb=Bar.Read(new MemoryStream(File.ReadAllBytes(a[1]+"/B_EX3010.mdlx"))); var sk=ModelSkeletal.Read(mb.First(e=>e.Type==Bar.EntryType.Model).Stream); var tt=ModelTexture.Read(mb.First(e=>e.Type==Bar.EntryType.ModelTexture).Stream);
  Console.WriteLine($"bones {sk.Bones.Count} groups {sk.Groups.Count} tex {tt.Images.Count} tris {sk.Groups.Sum(g=>g.Mesh.Triangles.Count)}");
  for(int q=0;q<tt.Images.Count;q++){File.WriteAllBytes($"/tmp/w/tx{q}.idx",tt.Images[q].GetData());File.WriteAllBytes($"/tmp/w/tx{q}.pal",tt.Images[q].GetClut());}
  using var bw=new BinaryWriter(File.Create("/tmp/w/chk.bin")); bw.Write(sk.Groups.Sum(g=>g.Mesh.Triangles.Count)*3);
  foreach(var g in sk.Groups) foreach(var t in g.Mesh.Triangles) foreach(var v in t){var q=g.Mesh.Vertices[v];bw.Write((int)g.Header.TextureIndex);bw.Write(q.U);bw.Write(q.V);}
  void Pose(Matrix4x4[] w){foreach(var g in sk.Groups) foreach(var t in g.Mesh.Triangles) foreach(var v in t){var q=ModelCommon.getAbsolutePosition(g.Mesh.Vertices[v].BPositions,w);bw.Write(q.X);bw.Write(q.Y);bw.Write(q.Z);}}
  Pose(ModelCommon.GetBoneMatrices(sk.Bones));
  var sb=Bar.Read(new MemoryStream(File.ReadAllBytes(a[1]+"/B_EX3010.mset"))); var JJ=JsonDocument.Parse(File.ReadAllText("in.json")).RootElement;
  foreach(var m in JJ.GetProperty("motions").EnumerateArray()){ var id=m.GetProperty("ids")[0].GetInt32(); var ms=Bar.Read(sb[id].Stream)[0].Stream; var bb=new byte[ms.Length]; ms.Position=0; ms.Read(bb); var ip=new Motion.InterpolatedMotion(new MemoryStream(bb));
    foreach(var ct in m.GetProperty("chk").EnumerateArray()){ float t=ct.GetSingle(); var ch=new float[sk.Bones.Count,9]; foreach(var p in ip.InitialPoses) ch[p.BoneId,p.Channel]=p.Value;
      foreach(var fc in ip.FCurvesForward){ var ks=Enumerable.Range((ushort)fc.KeyStartId,fc.KeyCount).Select(i=>ip.FCurveKeys[i]).ToList(); int k=0; while(k+1<ks.Count-1&&ip.KeyTimes[ks[k+1].Time]<t)k++; float t0=ip.KeyTimes[ks[k].Time],t1=ip.KeyTimes[ks[k+1].Time],v0=ip.KeyValues[(ushort)ks[k].ValueId],v1=ip.KeyValues[(ushort)ks[k+1].ValueId]; ch[fc.JointId,fc.Channel&15]=v0+(v1-v0)*(t-t0)/(t1-t0);}
      var w=new Matrix4x4[sk.Bones.Count]; for(int i=0;i<w.Length;i++){w[i]=Matrix4x4.CreateScale(ch[i,0],ch[i,1],ch[i,2])*Matrix4x4.CreateRotationX(ch[i,3])*Matrix4x4.CreateRotationY(ch[i,4])*Matrix4x4.CreateRotationZ(ch[i,5])*Matrix4x4.CreateTranslation(ch[i,6],ch[i,7],ch[i,8]); var pa=sk.Bones[i].ParentIndex; if(pa>=0) w[i]*=w[pa];} Pose(w);} }
  return; }
var J = JsonDocument.Parse(File.ReadAllText("in.json")).RootElement; string outd = a[1]; Directory.CreateDirectory(outd);
float F(JsonElement e) => e.GetSingle();
// ---- model
var bones = new List<ModelCommon.Bone>(); int bi=0;
var used = J.GetProperty("vb").EnumerateArray().Select(x=>x.GetInt32()).ToHashSet();
foreach (var b in J.GetProperty("bones").EnumerateArray()) { var v=b.EnumerateArray().Select(x=>x.GetSingle()).ToArray();
  bones.Add(new ModelCommon.Bone{Index=(short)bi,SiblingIndex=-1,ChildIndex=-1,ParentIndex=(short)v[0],Flags=used.Contains(bi)?0:3,ScaleX=v[1],ScaleY=v[2],ScaleZ=v[3],RotationX=v[4],RotationY=v[5],RotationZ=v[6],TranslationX=v[7],TranslationY=v[8],TranslationZ=v[9]}); bi++; }
for (int i=0;i<bones.Count;i++) { var kids=bones.Where(x=>x.ParentIndex==i).ToList(); if(kids.Count>0){bones[i].ChildIndex=kids[0].Index; for(int k=0;k+1<kids.Count;k++) kids[k].SiblingIndex=kids[k+1].Index;}
  foreach(var k in kids) if(k.TranslationX!=0&&k.TranslationY==0&&k.TranslationZ==0){bones[i].ScaleW=k.TranslationX;break;} }
var vb=J.GetProperty("vb").EnumerateArray().Select(x=>x.GetInt32()).ToArray();
var vp=J.GetProperty("vp").EnumerateArray().Select(x=>{var q=x.EnumerateArray().Select(F).ToArray();return new Vector3(q[0],q[1],q[2]);}).ToArray();
var uv=J.GetProperty("uv").EnumerateArray().Select(x=>{var q=x.EnumerateArray().Select(F).ToArray();return ((short)MathF.Round(q[0]*4096),(short)MathF.Round(q[1]*4096));}).ToArray();
var tri=J.GetProperty("tri").EnumerateArray().Select(x=>x.EnumerateArray().Select(y=>y.GetInt32()).ToArray()).ToArray();
var tex=J.GetProperty("tex").EnumerateArray().Select(x=>x.GetInt32()).ToArray();
var mats=ModelCommon.GetBoneMatrices(bones);
VifCommon.VifVertex Vx(int i)=>new(){UvCoord=new(uv[i].Item1,uv[i].Item2),AbsolutePosition=Vector3.Transform(vp[i],mats[vb[i]]),RelativePositions=new(){new(){BoneIndex=vb[i],Coord=vp[i],Weight=1}}};
var groups=tex.Distinct().OrderBy(x=>x).ToArray();
var model=new ModelSkeletal{ModelHeader=new(){Type=3},BoneCount=(ushort)bones.Count,TextureCount=(ushort)J.GetProperty("textures").GetArrayLength(),GroupCount=groups.Length,Bones=bones,Groups=new()};
var all=Enumerable.Range(0,vp.Length).Select(i=>Vector3.Transform(vp[i],mats[vb[i]])).ToArray();
model.BoneData=new(){BoundingBoxMinX=all.Min(q=>q.X)-20,BoundingBoxMinY=all.Min(q=>q.Y)-20,BoundingBoxMinZ=all.Min(q=>q.Z)-20,BoundingBoxMinW=1,BoundingBoxMaxX=all.Max(q=>q.X)+20,BoundingBoxMaxY=all.Max(q=>q.Y)+20,BoundingBoxMaxZ=all.Max(q=>q.Z)+20,BoundingBoxMaxW=1,BoneReferences=Enumerable.Repeat(-1,56).ToArray()};
int baseA=VifUtils.calcBaseAddress(bones.Count,groups.Length);
foreach(var g in groups){ var vm=new VifMesh{BoneMatrices=mats}; for(int t=0;t<tri.Length;t++) if(tex[t]==g) vm.Faces.Add(new(Vx(tri[t][0]),Vx(tri[t][1]),Vx(tri[t][2])));
  var gr=VifProcessor.getSkeletalGroup(VifProcessor.vifMeshToDmaVifPackets(vm),(uint)g,baseA); gr.Header.TextureIndex=(uint)g; model.Groups.Add(gr); baseA+=VifProcessor.getGroupSize(gr);}
var mo=new MemoryStream(); model.Write(mo);
var imgs=J.GetProperty("textures").EnumerateArray().Select(t=>new Imgd(new Size(t.GetProperty("w").GetInt32(),t.GetProperty("h").GetInt32()),PixelFormat.Indexed8,Convert.FromBase64String(t.GetProperty("idx").GetString()),Convert.FromBase64String(t.GetProperty("pal").GetString()),false)).ToArray();
var tx=new MemoryStream(); new ModelTexture(imgs).Write(tx);
// ---- body collision: hit/target capsules around the torso, bg + obj cylinder at the root
var col=new ModelCollision(new MemoryStream(new byte[64])){Enable=1};
// bone 16384 = "no bone": the shape follows the object itself; PositionHeight = height of its centre above the ground
ObjectCollision C(ObjectCollision.TypeEnum t,ObjectCollision.ShapeEnum sh,int bone,short ph,short r,short h)=>new(){Group=0,Parts=0,Argument=0,Type=t,Shape=sh,Bone=(short)bone,PositionHeight=ph,Radius=r,Height=h};
var EL=ObjectCollision.ShapeEnum.ELLIPSOID; var HIT=ObjectCollision.TypeEnum.HIT;
col.EntryList.AddRange(new[]{C(ObjectCollision.TypeEnum.BG,EL,16384,90,40,50),C(ObjectCollision.TypeEnum.OBJ,EL,16384,90,40,55)});
if(bones.Count>137) col.EntryList.AddRange(new[]{C(HIT,EL,83,0,40,40),C(HIT,EL,4,0,38,40),C(HIT,EL,44,0,32,45),C(HIT,EL,54,0,32,45),C(HIT,EL,137,0,22,22),C(ObjectCollision.TypeEnum.TARGET,ObjectCollision.ShapeEnum.SPHERE,16384,80,50,50)});
else col.EntryList.AddRange(new[]{C(HIT,EL,16384,95,45,95),C(ObjectCollision.TypeEnum.TARGET,ObjectCollision.ShapeEnum.SPHERE,16384,110,10,10)});
var cs=col.toStream();
Bar.Entry E(Bar.EntryType t,string n,Stream s,int ix=0){s.Position=0;return new(){Type=t,Name=n,Index=ix,Stream=s};}
var mdlx=new MemoryStream(); Bar.Write(mdlx,new[]{E(Bar.EntryType.Model,"b_ex",mo),E(Bar.EntryType.ModelTexture,"tex",tx),E(Bar.EntryType.ModelCollision,"coll",cs)}); File.WriteAllBytes($"{outd}/B_EX3010.mdlx",mdlx.ToArray());
// ---- motions; a KH2 motion id equals the KH1 motion id
var slots=new Bar.Entry[264];
foreach(var m in J.GetProperty("motions").EnumerateArray()){ var ip=Motion.InterpolatedMotion.CreateEmpty(); var h=ip.InterpolatedMotionHeader; int fr=m.GetProperty("frames").GetInt32();
  h.BoneCount=h.TotalBoneCount=(short)bones.Count; h.FrameCount=fr; h.FrameData.FrameStart=0;h.FrameData.FrameEnd=fr/2f;h.FrameData.FramesPerSecond=30;h.FrameData.FrameReturn=m.GetProperty("ret").GetInt32()/2f;
  var rt=m.GetProperty("root").EnumerateArray().Select(q=>q.GetInt32()).ToArray(); var re=m.GetProperty("rend").EnumerateArray().Select(F).ToArray(); if(rt.Any(q=>q>=0)){ip.RootPosition.NotUnit=1; ip.RootPosition.TranslateX=re[0];ip.RootPosition.TranslateY=re[1];ip.RootPosition.TranslateZ=re[2]; for(int q=0;q<3;q++) ip.RootPosition.FCurveId[6+q]=rt[q];}
  var lo=m.GetProperty("lo").EnumerateArray().Select(F).ToArray();var hi=m.GetProperty("hi").EnumerateArray().Select(F).ToArray();
  h.BoundingBox=new(){BoundingBoxMinX=lo[0],BoundingBoxMinY=lo[1],BoundingBoxMinZ=lo[2],BoundingBoxMinW=1,BoundingBoxMaxX=hi[0],BoundingBoxMaxY=hi[1],BoundingBoxMaxZ=hi[2],BoundingBoxMaxW=1};
  foreach(var p in m.GetProperty("pose").EnumerateArray()) ip.InitialPoses.Add(new(){BoneId=p[0].GetInt16(),Channel=p[1].GetInt16(),Value=F(p[2])});
  var times=new SortedSet<float>(); foreach(var c in m.GetProperty("curves").EnumerateArray()) foreach(var k in c[2].EnumerateArray()) times.Add(F(k[0]));
  var tl=times.ToList(); ip.KeyTimes.AddRange(tl); ip.KeyTangents.Add(0); var vals=new Dictionary<float,int>();
  foreach(var c in m.GetProperty("curves").EnumerateArray()){ int ks=ip.FCurveKeys.Count,n=0; if(ks>32767) throw new Exception("too many keys");
    foreach(var k in c[2].EnumerateArray()){ var val=MathF.Round(F(k[1]),3); if(!vals.TryGetValue(val,out var id)){id=vals.Count;vals[val]=id;ip.KeyValues.Add(val);} 
      ip.FCurveKeys.Add(new(){Type=Motion.Interpolation.Linear,Time=(short)tl.BinarySearch(F(k[0])),ValueId=(short)(ushort)id}); n++; }
    ip.FCurvesForward.Add(new(){JointId=c[0].GetInt16(),Channel=c[1].GetByte(),KeyStartId=(short)ks,KeyCount=(byte)n}); }
  for(short b=0;b<bones.Count;b++) ip.Joints.Add(new(b));
  var raw=ip.toStream(); int anim=m.GetProperty("anim").GetInt32(); string nm=$"X{anim:00}";
  int dup=0; foreach(var id in m.GetProperty("ids").EnumerateArray()){ if(dup++>0){slots[id.GetInt32()]=E(Bar.EntryType.Anb,nm,new MemoryStream(),1);continue;} var anb=new MemoryStream(); Bar.Write(anb,new[]{E(Bar.EntryType.Motion,nm,raw),E(Bar.EntryType.MotionTriggers,nm,new MemoryStream(new byte[]{0,0,4,0}))}); slots[id.GetInt32()]=E(Bar.EntryType.Anb,nm,anb); }
  Console.WriteLine($"{nm} keys {ip.FCurveKeys.Count} values {ip.KeyValues.Count} bytes {raw.Length}"); }
// ---- Sora's floating motion for the grab: Lingering Will's own container (motion 252) with KH1's motion in its first full sub-entry
{ var lw=Bar.Read(new MemoryStream(File.ReadAllBytes(a[2]))); var src=lw[252]; var raw0=new byte[src.Stream.Length]; src.Stream.Position=0; src.Stream.ReadExactly(raw0); var inner=Bar.Read(new MemoryStream(raw0));
  Console.WriteLine($"252 {src.Type} {src.Name} set {inner.Motionset} entries {inner.Count}");
  var body=Bar.Read(inner[2].Stream); var fl=Bar.Read(new MemoryStream(File.ReadAllBytes(a[3])));
  void H(string n,Stream st){st.Position=0; var b=new byte[st.Length]; st.ReadExactly(b); var h=new Motion.InterpolatedMotion(new MemoryStream(b)).InterpolatedMotionHeader; Console.WriteLine($"{n} bones {h.BoneCount}/{h.TotalBoneCount} fc {h.FrameCount} {h.FrameData.FrameStart}/{h.FrameData.FrameEnd}/{h.FrameData.FramesPerSecond}/{h.FrameData.FrameReturn}"); st.Position=0;}
  foreach(var e in body) Console.WriteLine($"  had {e.Type} {e.Name} {e.Index} {e.Stream.Length}"); foreach(var e in fl) Console.WriteLine($"  new {e.Type} {e.Name} {e.Index} {e.Stream.Length}");
  H("theirs",body[0].Stream); H("ours",fl[0].Stream); body[0].Stream=fl[0].Stream;
  if(body[1].Stream.Length<0x80){ var tb=new byte[body[1].Stream.Length]; body[1].Stream.Position=0; body[1].Stream.ReadExactly(tb); Console.WriteLine("triggers "+Convert.ToHexString(tb)); body[1].Stream.Position=0; }
  var bo=new MemoryStream(); Bar.Write(bo,body); bo.Position=0; 
  // the empty copies in the container are links to other entries: keep its table as it is, put the new data at the end and point the old users there
  int I(int q)=>BitConverter.ToInt32(raw0,q); int nE=I(4),oldO=I(16+2*16+8),oldS=I(16+2*16+12),end=(raw0.Length+15)&~15,uses=0; var bb=bo.ToArray(); var ot=new byte[(end+bb.Length+15)&~15]; raw0.CopyTo(ot,0); bb.CopyTo(ot,end);
  for(int q=0;q<nE;q++) if(I(16+q*16+8)==oldO&&I(16+q*16+12)==oldS){ BitConverter.GetBytes(end).CopyTo(ot,16+q*16+8); BitConverter.GetBytes(bb.Length).CopyTo(ot,16+q*16+12); uses++; }
  Console.WriteLine($"entry 2 at {oldO:x} size {oldS} used by {uses}"); var io=new MemoryStream(ot); if(slots[252]!=null) throw new Exception("slot 252 in use"); slots[252]=E(src.Type,src.Name,io); }
int dum=0; for(int i=0;i<slots.Length;i++) slots[i]??=E(Bar.EntryType.Anb,"DUMM",new MemoryStream(),dum++==0?0:1);
var mset=new MemoryStream(); Bar.Write(mset,slots); File.WriteAllBytes($"{outd}/B_EX3010.mset",mset.ToArray());
Console.WriteLine($"mdlx {mdlx.Length} mset {mset.Length} groups {groups.Length}");
