using OpenKh.Command.MapGen.Models; using OpenKh.Command.MapGen.Utils; using OpenKh.Kh2; using System.Numerics; using System.Drawing;
using System; using System.IO; using System.Linq; using System.Collections.Generic; using XC=Xe.Graphics.Color;
class P{ static void Main(string[] a){ var R=a.Length>0?a[0]:"/home/user/kh1boss/room/";
 var imgs=new List<Imgd>(); using(var r=new BinaryReader(File.OpenRead(R+"tex.bin"))){ int n=r.ReadInt32(); for(int i=0;i<n;i++){int w=r.ReadInt32(),h=r.ReadInt32(); var px=r.ReadBytes(w*h); var pal=r.ReadBytes(1024); imgs.Add(Imgd.Create(new Size(w,h),OpenKh.Imaging.PixelFormat.Indexed8,px,pal,false));}}
 var F=new List<SingleFace>(); var mats=new List<MaterialDef>();
 SingleFace Mk(MaterialDef m,Vector3[] p,Vector2[] uv,XC[] c){ var g=Vector3.Zero; foreach(var v in p) g+=v/p.Length; return new SingleFace{matDef=m,referencePosition=g,positionList=p,uvList=uv,colorList=c,normalList=p.Select(_=>-Vector3.UnitY).ToArray()};}
 using(var r=new BinaryReader(File.OpenRead(R+"room.bin"))){ int n=r.ReadInt32(); for(int i=0;i<n;i++){ r.ReadInt32();r.ReadInt32(); int t=r.ReadInt32(),sky=r.ReadInt32(); mats.Add(new MaterialDef{name="m"+i,noclip=true,noShadow=sky==1||t==1,transparentFlag=(short)t,priority=i,textureOptions=new TextureOptions{addressU="Repeat",addressV="Repeat"}});}
  int k=r.ReadInt32(); for(int i=0;i<k;i++){ var m=mats[r.ReadInt32()]; var p=new Vector3[3];var u=new Vector2[3];var c=new XC[3]; for(int j=0;j<3;j++){ float x=r.ReadSingle(),y=r.ReadSingle(),z=r.ReadSingle(); p[j]=new(x,-y,-z); u[j]=new(r.ReadSingle(),r.ReadSingle()); c[j]=new XC(r.ReadByte(),r.ReadByte(),r.ReadByte(),r.ReadByte()); } F.Add(Mk(m,p,u,c)); } }
 using(var r=new BinaryReader(File.OpenRead(R+"col.bin"))) for(int s=0;s<2;s++){ int k=r.ReadInt32(); 
  var bw=new MaterialDef{name="col"+s,nodraw=true,noclip=s==1,cameraClip=s==1,surfaceFlags=0x3f1,ground=0}; var bf=new MaterialDef{name="flo"+s,nodraw=true,noclip=s==1,cameraClip=true,surfaceFlags=0x3f1,ground=0};
  var bl=new MaterialDef{name="lit",nodraw=true,noclip=true,lightClip=true,surfaceFlags=0x803f1};
  for(int i=0;i<k;i++){ r.ReadUInt32(); var ty=r.ReadUInt32(); var grd=r.ReadUInt32(); int nv=r.ReadInt32(); var p=new Vector3[nv]; for(int j=0;j<nv;j++) p[j]=new(r.ReadSingle(),-r.ReadSingle(),-r.ReadSingle()); Array.Reverse(p); F.Add(Mk(grd==16?bf:bw,p,new Vector2[nv],new XC[nv])); if(grd==16) F.Add(Mk(bl,p,new Vector2[nv],new XC[nv])); } }
 uint C(int r_,int g,int b,int al)=>(uint)(r_|g<<8|b<<16|al<<24);
 var cfg=new MapGenConfig{ fog=new MapGenConfig.FogData{color=C(0x37,0x30,0x3f,0x1c),min=650,max=70000,near=0xC6,far=255}, onColorTable=new uint[]{0x80808080} };
 var b=new MapBuilder(F,cfg,m=>imgs[int.Parse(m.name[1..])]);
 var es=b.GetBarEntries(null).ToArray(); using(var o=File.Create(R+"room.map")) Bar.Write(o,es);
 { var mt=es.First(e=>e.Type==Bar.EntryType.ModelTexture).Stream; mt.Position=0; var T=ModelTexture.Read(mt).Images; string H(byte[] x)=>Convert.ToHexString(System.Security.Cryptography.MD5.HashData(x)); var hs=imgs.Select(x=>H(x.GetData())+H(x.GetClut())).ToList();   // which picture of hd/ goes to each texture of the map
  var ix=T.Select(x=>{ var k=H(x.GetData())+H(x.GetClut()); return Enumerable.Range(0,hs.Count).Where(i=>hs[i]==k).ToArray(); }).ToList(); Console.WriteLine("matches "+string.Join(" ",ix.Select(x=>string.Join("/",x)))); if(ix.Count==hs.Count) { var u=new List<int>(); foreach(var x in ix) u.Add(x.First(i=>!u.Contains(i))); ix=u.Select(i=>new[]{i}).ToList(); } if(ix.All(x=>x.Length==1)) File.WriteAllText(R+"order.txt",string.Join(" ",ix.Select(x=>x[0]))); es.First(e=>e.Type==Bar.EntryType.ModelTexture).Stream.Position=0; }
 foreach(var e in es) Console.WriteLine($"{e.Type} {e.Name} {e.Stream.Length}"); 
 }}
