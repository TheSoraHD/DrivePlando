using OpenKh.Kh2; using OpenKh.Kh2.Ard; using OpenKh.Patcher;
var R="/home/user/kh1boss/"; var mod=args[0]+"/"; var ai=args[1];
MemoryStream Rd(string p)=>new(File.ReadAllBytes(p));
void Put(string model,string ai,string o){ var es=Bar.Read(Rd(model)).Where(e=>e.Type!=Bar.EntryType.Bdx).ToList(); es.Add(new(){Type=Bar.EntryType.Bdx,Name="b_ex",Stream=Rd(ai)}); using var f=File.Create(o); Bar.Write(f,es);}
Put(R+"out19/B_EX3010.mdlx",ai,mod+"files/obj/B_EX3010.mdlx");
File.Copy(R+"out19/B_EX3010.mset",mod+"files/obj/B_EX3010.mset",true);
var G=R+"tst/game/"; var O=R+"tst/outp/"; foreach(var d in new[]{G,O}) if(Directory.Exists(d)) Directory.Delete(d,true);
Directory.CreateDirectory(G+"ard/us"); Directory.CreateDirectory(G+"obj"); File.WriteAllText(G+"obj/N_HB550_BTL2.a.us","fake"); using(var f=File.Create(G+"obj/N_CM040_BTL.mdlx")) Bar.Write(f,new[]{new Bar.Entry{Type=Bar.EntryType.Bdx,Name="n_cm",Stream=new MemoryStream(new byte[64])}});
var rooms=new[]{"eh14"};
using(var f=File.Create(G+"00objentry.bin")) Objentry.Write(f,new List<Objentry>{new(){ObjectId=1,ModelName="A",AnimationName="A.mset"}});
foreach(var q in rooms) File.Copy("/tmp/w/kh2/eh14.ard",G+$"ard/us/{q}.ard");
Directory.CreateDirectory(G+"bgm"); File.WriteAllText(G+"bgm/music087.win32.scd","KH2-087"); Directory.CreateDirectory(G+"msg/us"); { var mm=new MemoryStream(); OpenKh.Kh2.Msg.Write(mm,new(){new(){Id=16448,Data=new byte[]{0x2e,0}}}); using var f=File.Create(G+"msg/us/eh.bar"); Bar.Write(f,new[]{new Bar.Entry{Type=Bar.EntryType.List,Name="eh",Stream=mm}}); }
File.Copy("/mnt/user-data/uploads/e47189c5-00battle.bin",G+"00battle.bin"); File.Copy("/home/user/thesorahd/kh2sephirothas/03system.bin",G+"03system.bin");
File.Copy("/home/user/thesorahd/kh2sephirothas/ard/us/hb01.ard",G+"ard/us/hb12.ard"); File.Copy("/home/user/thesorahd/kh2sephirothas/07localset.bin",G+"07localset.bin"); File.Copy("/home/user/thesorahd/kh2sephirothas/libretto-hb.bar",G+"libretto-hb.bar"); File.Copy("/home/user/thesorahd/kh2sephirothas/msg/us/hb.bar",G+"msg/us/hb.bar");
OpenKh.Patcher.Metadata md; using(var s=File.OpenRead(mod+"mod.yml")) md=OpenKh.Patcher.Metadata.Read(s);
new PatcherProcessor().Patch(G,O,md,mod,2,false,new Dictionary<string,string>(),"kh2");
foreach(var x in Objentry.Read(Rd(O+"00objentry.bin"))) Console.WriteLine($"obj {x.ObjectId} {x.ModelName} {x.AnimationName}");
foreach(var q in rooms) foreach(var e in Bar.Read(Rd(O+$"ard/us/{q}.ard")).Where(z=>z.Type==Bar.EntryType.AreaDataSpawn)) Console.WriteLine(q+" "+e.Name+" "+string.Join(",",SpawnPoint.Read(e.Stream).FirstOrDefault()?.Entities.Select(z=>z.ObjectId)??new int[0]));
foreach(var f in Directory.GetFiles(O+"obj")) Console.WriteLine(f[O.Length..]+" "+new FileInfo(f).Length); Console.WriteLine(Directory.GetFiles(O,"*.png",SearchOption.AllDirectories).Length+" png");
foreach(var f in Directory.GetFiles(O+"msn","*",SearchOption.AllDirectories)) Console.WriteLine($"msn {f[O.Length..]} {new FileInfo(f).Length}");
foreach(var e in Bar.Read(Rd(O+"obj/B_EX3010.mdlx"))) Console.WriteLine($"part {e.Type} {e.Stream.Length}");
foreach(var f in Directory.GetFiles(O+"obj","*.a.*")) { if(new FileInfo(f).Length<100) continue; var b=Bar.Read(Rd(f)); var pe=b.First(e=>e.Type==Bar.EntryType.Pax).Stream; if(pe.Length<100) continue; pe.Position=0; var px=new Pax(pe); Console.WriteLine($"{Path.GetFileName(f)} pax {px.Elements?.Count} effects {px.DpxPackage?.ParticleEffects.Count} dpds {px.DpxPackage?.DpdList.Count} programs {px.DpxPackage?.DpdList.Sum(d=>d.ParticleDataList.Count)}"); break; }
foreach(var f in Directory.Exists(O+"map")?Directory.GetFiles(O+"map","*",SearchOption.AllDirectories):new string[0]) Console.WriteLine(f[O.Length..]+" "+string.Join(",",Bar.Read(Rd(f)).Select(e=>e.Name)));

foreach(var e in Bar.Read(Rd(O+"ard/us/eh14.ard"))) { Console.Write($"{e.Name}:{(int)e.Type}:{e.Stream.Length} "); if(e.Name=="evt") foreach(var q2 in AreaDataScript.Read(e.Stream).Where(z=>z.ProgramId is 0x3a or 0x65)) Console.WriteLine("\n"+q2); }
if(File.Exists(O+"msg/us/eh.bar")) foreach(var q2 in OpenKh.Kh2.Msg.Read(Bar.Read(Rd(O+"msg/us/eh.bar"))[0].Stream)) Console.Write($"[{q2.Id}:{q2.Data.Length}] ");
foreach(var d2 in new[]{"anm","bgm"}) if(Directory.Exists(O+d2)) Console.WriteLine(d2+" "+string.Join(" ",Directory.GetFiles(O+d2,"*",SearchOption.AllDirectories).Where(z=>!z.Contains("/fm/")&&!z.Contains("/jp/")).Take(8).Select(z=>z[O.Length..])));

{ List<OpenKh.Kh2.Battle.Bons> T(string p)=>OpenKh.Kh2.Battle.Bons.Read(Bar.Read(Rd(p)).First(e=>e.Name=="bons").Stream); var t0=T(G+"00battle.bin"); var t1=T(O+"00battle.bin");
 foreach(var z in t1.Where(z=>z.RewardId==32)) Console.WriteLine($"bons 32 char {z.CharacterId} item {z.BonusItem1} {z}");
 string K(OpenKh.Kh2.Battle.Bons z)=>$"{z.RewardId} {z.CharacterId} {z.DriveGaugeUpgrade} {z.ArmorSlotUpgrade} {z}"; if(t0.Count!=t1.Count||!t0.Where(z=>z.RewardId!=32).Select(K).OrderBy(z=>z).SequenceEqual(t1.Where(z=>z.RewardId!=32).Select(K).OrderBy(z=>z))) throw new Exception("bons"); }
{ List<OpenKh.Kh2.SystemData.Trsr> T(string p)=>OpenKh.Kh2.SystemData.Trsr.Read(Bar.Read(Rd(p)).First(e=>e.Name=="trsr").Stream); var t0=T(G+"03system.bin"); var t1=T(O+"03system.bin"); var w=t1[^1];
 Console.WriteLine($"trsr {t0.Count}->{t1.Count} last {w.Id} item {w.ItemId} {w.Type} world {w.World}"); if(t1.Count!=t0.Count+1||w.Id!=600||w.ItemId!=73||t0.Zip(t1).Any(z=>z.First.Id!=z.Second.Id||z.Second.ItemId!=(z.First.Id==285?462:z.First.Id==311?471:z.First.ItemId))) throw new Exception("trsr");
 foreach(var (a,b) in Bar.Read(Rd(G+"03system.bin")).Zip(Bar.Read(Rd(O+"03system.bin")))) if(a.Name!=b.Name||a.Name!="trsr"&&a.Stream.Length!=b.Stream.Length) throw new Exception("system "+a.Name); }
{ Bar.Entry A(string p)=>Bar.Read(Rd(p)).First(e=>e.Name=="atkp"); byte[] B(Bar.Entry e){ var m=new MemoryStream(); e.Stream.Position=0; e.Stream.CopyTo(m); return m.ToArray(); }
 var x0=B(A(G+"00battle.bin")); var x1=B(A(O+"00battle.bin")); int n0=BitConverter.ToInt32(x0,4),n1=BitConverter.ToInt32(x1,4); bool same=x0.AsSpan(8,n0*48).SequenceEqual(x1.AsSpan(8,n0*48));
 Console.WriteLine($"\natkp {n0}->{n1} original rows unchanged {same}, new: "+string.Join(" ",Enumerable.Range(n0,n1-n0).Select(i=>BitConverter.ToUInt16(x1,8+48*i+2)+"/pow"+BitConverter.ToUInt16(x1,8+48*i+6)+"/self"+x1[8+48*i+19]+"/other"+x1[8+48*i+20]+"/flags"+x1[8+48*i+18]+"/react"+x1[8+48*i+10]+"/int"+BitConverter.ToUInt16(x1,8+48*i+36))));
 if(!same||n1!=n0+7) throw new Exception("atkp");
 foreach(var (a,b) in Bar.Read(Rd(G+"00battle.bin")).Zip(Bar.Read(Rd(O+"00battle.bin")))) if(a.Name!=b.Name||a.Name!="atkp"&&a.Name!="bons"&&!B(a).SequenceEqual(B(b))) throw new Exception("battle "+a.Name); }
