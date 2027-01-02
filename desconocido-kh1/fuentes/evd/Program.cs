// evd dump <ev...>            print events
// evd anb <mot.json> <outdir> KH1 motions -> KH2 .anb
// evd ev <scene.json> <out>   scene description -> KH2 event
using System.Text.Json; using OpenKh.Kh2; using OpenKh.Kh2.Ard;
var o=new JsonSerializerOptions{IncludeFields=true};
float F(JsonElement e)=>e.GetSingle();
if(args[0]=="dump"){ foreach(var f in args.Skip(1)){ Console.WriteLine("=== "+f); using var s=File.OpenRead(f); foreach(var e in Event.Read(s)){ var j=JsonSerializer.Serialize<object>(e,o); Console.WriteLine(e.GetType().Name+" "+(j.Length>900?j[..900]+"…":j)); if(e is Event.ReadAssets r) foreach(var x in r.Set) Console.WriteLine("    "+x.GetType().Name+" "+JsonSerializer.Serialize<object>(x,o)); } } return; }
if(args[0]=="anb"){ var J=JsonDocument.Parse(File.ReadAllText(args[1])).RootElement; int nb=J.GetProperty("nb").GetInt32(); Directory.CreateDirectory(args[2]);
  foreach(var m in J.GetProperty("motions").EnumerateArray()){ var ip=Motion.InterpolatedMotion.CreateEmpty(); var h=ip.InterpolatedMotionHeader; int fr=m.GetProperty("frames").GetInt32(); var nm=m.GetProperty("name").GetString();
    h.BoneCount=h.TotalBoneCount=(short)nb; h.FrameCount=fr; h.FrameData.FrameStart=0;h.FrameData.FrameEnd=fr/2f;h.FrameData.FramesPerSecond=30;h.FrameData.FrameReturn=m.GetProperty("ret").GetInt32()/2f;
    var rt=m.GetProperty("root").EnumerateArray().Select(q=>q.GetInt32()).ToArray(); var re=m.GetProperty("rend").EnumerateArray().Select(F).ToArray(); if(rt.Any(q=>q>=0)){ip.RootPosition.NotUnit=1; ip.RootPosition.TranslateX=re[0];ip.RootPosition.TranslateY=re[1];ip.RootPosition.TranslateZ=re[2]; for(int q=0;q<3;q++) ip.RootPosition.FCurveId[6+q]=rt[q];}
    var lo=m.GetProperty("lo").EnumerateArray().Select(F).ToArray();var hi=m.GetProperty("hi").EnumerateArray().Select(F).ToArray();
    h.BoundingBox=new(){BoundingBoxMinX=lo[0],BoundingBoxMinY=lo[1],BoundingBoxMinZ=lo[2],BoundingBoxMinW=1,BoundingBoxMaxX=hi[0],BoundingBoxMaxY=hi[1],BoundingBoxMaxZ=hi[2],BoundingBoxMaxW=1};
    foreach(var p in m.GetProperty("pose").EnumerateArray()) ip.InitialPoses.Add(new(){BoneId=p[0].GetInt16(),Channel=p[1].GetInt16(),Value=F(p[2])});
    var times=new SortedSet<float>(); foreach(var c in m.GetProperty("curves").EnumerateArray()) foreach(var k in c[2].EnumerateArray()) times.Add(F(k[0]));
    var tl=times.ToList(); ip.KeyTimes.AddRange(tl); ip.KeyTangents.Add(0); var vals=new Dictionary<float,int>();
    foreach(var c in m.GetProperty("curves").EnumerateArray()){ int ks=ip.FCurveKeys.Count,n=0; if(ks>32767) throw new Exception("too many keys");
      foreach(var k in c[2].EnumerateArray()){ var val=MathF.Round(F(k[1]),3); if(!vals.TryGetValue(val,out var id)){id=vals.Count;vals[val]=id;ip.KeyValues.Add(val);} ip.FCurveKeys.Add(new(){Type=Motion.Interpolation.Linear,Time=(short)tl.BinarySearch(F(k[0])),ValueId=(short)(ushort)id}); n++; }
      ip.FCurvesForward.Add(new(){JointId=c[0].GetInt16(),Channel=c[1].GetByte(),KeyStartId=(short)ks,KeyCount=(byte)n}); }
    for(short b=0;b<nb;b++) ip.Joints.Add(new(b));
    var raw=ip.toStream(); raw.Position=0; var anb=new MemoryStream(); string sn=nm[^4..];
    Bar.Write(anb,new[]{new Bar.Entry{Type=Bar.EntryType.Motion,Name=sn,Stream=raw},new Bar.Entry{Type=Bar.EntryType.MotionTriggers,Name=sn,Stream=new MemoryStream(new byte[]{0,0,4,0})}}); File.WriteAllBytes($"{args[2]}/{nm}.anb",anb.ToArray()); Console.WriteLine($"{nm} {anb.Length} vals {ip.KeyValues.Count}"); }
  return; }
if(args[0]=="ev"){ var J=JsonDocument.Parse(File.ReadAllText(args[1])).RootElement; var L=new List<Event.IEventEntry>(); 
  Event.IEventEntry Mk(JsonElement e){ var t=typeof(Event).GetNestedType(e[0].GetString()!)!; if(t==typeof(Event.ReadAssets)) return new Event.ReadAssets{FrameStart=e[1].GetProperty("FrameStart").GetInt16(),FrameEnd=e[1].GetProperty("FrameEnd").GetInt16(),Unk06=0,Set=e[1].GetProperty("Set").EnumerateArray().Select(Mk).ToList()};
    var r=(Event.IEventEntry)JsonSerializer.Deserialize(e[1].GetRawText(),t,o)!; foreach(var p in e[1].EnumerateObject()) if(t.GetProperty(p.Name)==null&&t.GetField(p.Name)==null) throw new Exception(t.Name+"."+p.Name); return r; }
  foreach(var e in J.EnumerateArray()) L.Add(Mk(e)); var ms=new MemoryStream(); Event.Write(ms,L); File.WriteAllBytes(args[2],ms.ToArray()); ms.Position=0; Console.WriteLine($"{args[2]} {ms.Length} entries {Event.Read(ms).Count}/{L.Count}"); return; }
if(args[0]=="rt"){ foreach(var f in args.Skip(1)){ var a=File.ReadAllBytes(f); var m=new MemoryStream(); Event.Write(m,Event.Read(new MemoryStream(a))); var b=m.ToArray(); int d=0; while(d<Math.Min(a.Length,b.Length)&&a[d]==b[d]) d++; Console.WriteLine($"{f} {a.Length} {b.Length} firstdiff {d:x} {Convert.ToHexString(a.Skip(d-16).Take(40).ToArray())} {Convert.ToHexString(b.Skip(d-16).Take(40).ToArray())}"); } }
if(args[0]=="evt"){ var bar=Bar.Read(new MemoryStream(File.ReadAllBytes(args[1]))); var s=bar.First(e=>e.Name=="evt").Stream; s.Position=0; var P=AreaDataScript.Read(s); foreach(var id in new[]{0x3a,0x65}){ var t=AreaDataScript.Decompile(P.Where(p=>p.ProgramId==id)); t=t.Replace("Bgm 151 151",$"Bgm {args[3]} {args[3]}"); File.WriteAllText($"{args[2]}/evt_{id:x}.areadataprogram",t); Console.WriteLine(t); } }

if(args[0]=="rd"){ // evd rd <anb...> <outdir>: motion -> json, for study
  foreach(var f in args.Skip(1).SkipLast(1)){ var ms=Bar.Read(new MemoryStream(File.ReadAllBytes(f)))[0].Stream; var b=new byte[ms.Length]; ms.Position=0; ms.ReadExactly(b); var m=new Motion.InterpolatedMotion(new MemoryStream(b)); var h=m.InterpolatedMotionHeader;
    var J=new{h.BoneCount,h.TotalBoneCount,h.FrameCount,End=h.FrameData.FrameEnd,Pose=m.InitialPoses.Select(q=>new object[]{q.BoneId,q.Channel,q.Value}),Fwd=m.FCurvesForward.Select(q=>new object[]{q.JointId,q.Channel&15,Enumerable.Range((ushort)q.KeyStartId,q.KeyCount).Select(i=>new[]{m.KeyTimes[m.FCurveKeys[i].Time],m.KeyValues[(ushort)m.FCurveKeys[i].ValueId]})})};
    File.WriteAllText(args[^1]+"/"+Path.GetFileName(f)+".json",JsonSerializer.Serialize(J)); } }
