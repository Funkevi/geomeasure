using System;
using System.IO;
using System.Diagnostics;
using System.Windows.Forms;
using System.Security.Cryptography;
using System.Reflection;
[assembly:AssemblyTitle("GeoMeasure")]
[assembly:AssemblyVersion("0.2.1.0")]
class Entry {
 const string root=@"D:\Chatgpt projects\TerraMetrics-AI";
 static string Check(string s){
  string p=Path.GetFullPath(s);
  if(!p.StartsWith(root+"\\",StringComparison.OrdinalIgnoreCase)||p.IndexOf(':',2)>=0)throw new IOException("Outside GeoMeasure folder");
  for(string q=p;q!=null;q=Path.GetDirectoryName(q)){
   if((File.Exists(q)||Directory.Exists(q))&&(File.GetAttributes(q)&FileAttributes.ReparsePoint)!=0)throw new IOException("Links unavailable");
  }
  return p;
 }
 static string Hash(string p){
  using(var f=File.OpenRead(p))using(var h=SHA256.Create())return BitConverter.ToString(h.ComputeHash(f)).Replace("-","");
 }
 [STAThread] static int Main(string[] args){
  bool test=Array.IndexOf(args,"--test")>=0;
  try{
   string here=Check(AppDomain.CurrentDomain.BaseDirectory);
   if(new DriveInfo("D").AvailableFreeSpace<1200000000)throw new IOException("Free 1.2 GB on D:");
   Directory.SetCurrentDirectory(root);
#if SETUP
   string source=Check(Path.Combine(here,"TerraMetricsAI"));
   string dest=Check(root+@"\installed");
   if(Directory.Exists(dest))throw new IOException("Preserve the existing installation before updating.");
   if(!test&&MessageBox.Show("Install GeoMeasure preview to "+dest+"? Keep the project data folder in place.","GeoMeasure",MessageBoxButtons.OKCancel)!=DialogResult.OK)return 1;
   string tmp=Check(root+@"\.local\stage-"+Guid.NewGuid().ToString("N"));
   foreach(var line in File.ReadLines(Check(source+@"\files.sha256"))){
    string rel=line.Substring(66);
    if(rel.Contains("..")||Path.IsPathRooted(rel))throw new IOException("Invalid package path");
    string from=Check(source+"\\"+rel),to=Check(tmp+"\\"+rel);
    Directory.CreateDirectory(Path.GetDirectoryName(to));
    File.Copy(from,to);
    if(Hash(to)!=line.Substring(0,64))throw new IOException("Checksum mismatch");
   }
   if(!File.Exists(tmp+@"\TerraMetricsAI.exe"))throw new IOException("Incomplete package");
   Directory.Move(tmp,dest);
   if(!test)MessageBox.Show("Open "+dest+@"\TerraMetricsAI.exe","GeoMeasure");
   return 0;
#else
   var info=new ProcessStartInfo(Check(here+@"python\pythonw.exe"),"-B \""+Check(here+@"src\app.py")+"\""+(test?" --test":""));
   info.UseShellExecute=false;info.WorkingDirectory=root;
   foreach(string k in "HOME USERPROFILE APPDATA LOCALAPPDATA XDG_CACHE_HOME QTWEBENGINE_PROFILE QTWEBENGINE_CACHE_PATH PYTHONPYCACHEPREFIX".Split(' ')){
    string v=Check(root+@"\.local\cache\"+k);Directory.CreateDirectory(v);info.EnvironmentVariables[k]=v;
   }
   Directory.CreateDirectory(Check(root+@"\.local\temp"));
   foreach(string k in "TEMP TMP TMPDIR CPL_TMPDIR".Split(' '))info.EnvironmentVariables[k]=Check(root+@"\.local\temp");
   info.EnvironmentVariables["QTWEBENGINE_CHROMIUM_FLAGS"]="--disable-gpu --disable-background-networking --disable-disk-cache";
   if(test)info.EnvironmentVariables["QT_QPA_PLATFORM"]="offscreen";
   using(var child=Process.Start(info)){
    child.WaitForExit();
    if(child.ExitCode!=0)throw new IOException("Check survey archives, D: access and runtime. Run the CLI for details.");
   }
   return 0;
#endif
  }catch(Exception e){if(!test)MessageBox.Show(e.Message,"GeoMeasure");return 2;}
 }
}
