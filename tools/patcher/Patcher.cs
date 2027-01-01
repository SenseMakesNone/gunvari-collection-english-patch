// English patcher for Gunvari Collection + Time Crisis. Own code; the patch is built in. Build with tools/patcher/build.py
using System;using System.Drawing;using System.Drawing.Drawing2D;using System.IO;using System.Reflection;using System.Runtime.InteropServices;using System.Security.Cryptography;using System.Threading;using System.Windows.Forms;
[assembly:AssemblyTitle("Gunvari Collection + Time Crisis English Patcher")][assembly:AssemblyProduct("Gunvari Collection + Time Crisis English Patcher")][assembly:AssemblyCompany("Sense Makes None")][assembly:AssemblyVersion("1.0.0.0")]
public class PatchError:Exception{public PatchError(string m):base(m){}}
public static class Engine{
    public const long SIZE=3329818624;
    public const string SOURCE="c8477afb80b0780e11b229167b3c3bf2",RESULT="873b69785370607e66c847c65fcdf528";
    public static Stream Res(string n){return Assembly.GetExecutingAssembly().GetManifestResourceStream(n);}
    static string Hex(byte[] b){return BitConverter.ToString(b).Replace("-","").ToLowerInvariant();}
    static uint Adler(byte[] b,int n){uint a=1,s=0;int i=0;while(i<n){int e=Math.Min(n,i+5552);for(;i<e;i++){a+=b[i];s+=a;}a%=65521;s%=65521;}return s<<16|a;}
    static int Num(byte[] p,ref int i){return (int)Big(p,ref i);}
    static long Big(byte[] p,ref int i){long n=0;while(true){byte c=p[i++];n=n*128+(c&127);if(c<128)return n;}}
    static void Fill(Stream s,byte[] b,int n){int k=0;while(k<n){int r=s.Read(b,k,n-k);if(r<=0)throw new PatchError("The ISO ended too early. Try copying it again.");k+=r;}}
    // say(text, percent); stop() true = the person cancelled. The original is opened read-only.
    public static void Run(string src,string dst,Action<string,int> say,Func<bool> stop){
        string part=dst+".part";
        if(string.Equals(Path.GetFullPath(src),Path.GetFullPath(dst),StringComparison.OrdinalIgnoreCase))throw new PatchError("Choose a different name for the English ISO, so your original stays safe.");
        if(new FileInfo(src).Length!=SIZE)throw new PatchError("This isn't the right ISO: its size doesn't match the Japanese disc (SLPS-25165). Nothing was changed.");
        long free=long.MaxValue;try{free=new DriveInfo(Path.GetPathRoot(Path.GetFullPath(dst))).AvailableFreeSpace;}catch(ArgumentException){}
        if(free<SIZE+(1<<20))throw new PatchError("There isn't enough free space there. The English ISO needs 3.2 GB.");
        bool made=false;
        try{
            using(FileStream s=new FileStream(src,FileMode.Open,FileAccess.Read,FileShare.Read,1<<16)){
                byte[] b=new byte[1<<22];long at=0;
                using(MD5 h=MD5.Create()){int r;while((r=s.Read(b,0,b.Length))>0){if(stop())throw new OperationCanceledException();h.TransformBlock(b,0,r,null,0);at+=r;say("Step 1 of 2: checking your ISO...",(int)(at*40/SIZE));}
                    h.TransformFinalBlock(b,0,0);if(Hex(h.Hash)!=SOURCE)throw new PatchError("This ISO is a different version, already patched, or damaged. The patch needs an untouched copy. Nothing was changed.");}
                byte[] p;using(Stream z=Res("patch")){p=new byte[z.Length];Fill(z,p,p.Length);}
                using(FileStream o=new FileStream(part,FileMode.Create,FileAccess.Write,FileShare.None,1<<16))using(MD5 h=MD5.Create()){
                    made=true;int i=5;byte[] S=new byte[0],t=new byte[0];at=0;
                    while(i<p.Length){
                        if(stop())throw new OperationCanceledException();
                        if(p[i++]!=5)throw new PatchError("The patcher is damaged. Download it again.");
                        int sl=Num(p,ref i);long sp=Big(p,ref i);Num(p,ref i);int n=Num(p,ref i);i++;int dl=Num(p,ref i),il=Num(p,ref i),al=Num(p,ref i);
                        uint ck=(uint)p[i]<<24|(uint)p[i+1]<<16|(uint)p[i+2]<<8|p[i+3];i+=4;
                        int d=i,q=d+dl,a=q+il,e=a;i=a+al;if(S.Length<sl)S=new byte[sl];if(t.Length<n)t=new byte[n];s.Seek(sp,SeekOrigin.Begin);Fill(s,S,sl);int w=0;
                        while(q<e){byte c=p[q++];int l=Num(p,ref q);
                            if(c==1){Buffer.BlockCopy(p,d,t,w,l);d+=l;}else if(c==19){int f=Num(p,ref a);Buffer.BlockCopy(S,f,t,w,l);}else throw new PatchError("The patcher is damaged. Download it again.");w+=l;}
                        if(w!=n||Adler(t,n)!=ck)throw new PatchError("The patcher is damaged. Download it again.");
                        o.Write(t,0,n);h.TransformBlock(t,0,n,null,0);at+=n;say("Step 2 of 2: making the English ISO...",40+(int)(at*60/SIZE));
                    }
                    h.TransformFinalBlock(t,0,0);if(Hex(h.Hash)!=RESULT)throw new PatchError("The finished ISO didn't pass its check, so it was removed. Please try again.");o.Flush(true);
                }
            }
            if(File.Exists(dst))File.Delete(dst);File.Move(part,dst);made=false;
        }finally{if(made)try{File.Delete(part);}catch(IOException){}}
    }
}
public class Bar:Control{
    int v;public int Value{get{return v;}set{if(v!=value){v=value;Invalidate();}}}
    public Bar(){DoubleBuffered=true;}
    protected override void OnPaint(PaintEventArgs e){e.Graphics.Clear(Color.FromArgb(24,28,66));int w=Width*v/100;if(w>0)using(var b=new LinearGradientBrush(new Rectangle(0,0,Width,Height),Color.FromArgb(200,30,180),Color.FromArgb(110,235,255),0f))e.Graphics.FillRectangle(b,0,0,w,Height);}
}
public class Window:Form{
    [DllImport("user32.dll")]static extern bool SetProcessDPIAware();
    static Color BG=Color.FromArgb(0,4,29),CY=Color.FromArgb(110,235,255),PK=Color.FromArgb(200,30,180),TX=Color.FromArgb(230,235,250),BOX=Color.FromArgb(16,20,52);
    public TextBox src,dst;public Button pick,save,go;public Label status;public Bar bar;public volatile bool busy;volatile bool cancel;bool leave;float k;
    int Z(int x){return (int)Math.Round(x*k);}
    T Put<T>(T c,int x,int y,int w,int h)where T:Control{c.SetBounds(Z(x),Z(y),Z(w),Z(h));Controls.Add(c);return c;}
    Label Lab(string t,float pt,Color c,FontStyle f,int x,int y,int w,int h){return Put(new Label{Text=t,Font=new Font("Segoe UI",pt,f),ForeColor=c,BackColor=BG,UseMnemonic=false},x,y,w,h);}
    Button Btn(string t,Color b,int x,int y,int w,int h){var q=Put(new Button{Text=t,BackColor=b,ForeColor=Color.White,FlatStyle=FlatStyle.Flat,Font=new Font("Segoe UI",10,FontStyle.Bold)},x,y,w,h);q.FlatAppearance.BorderSize=0;return q;}
    TextBox Box(string n,int y){return Put(new TextBox{ReadOnly=true,BackColor=BOX,ForeColor=TX,BorderStyle=BorderStyle.FixedSingle,Font=new Font("Segoe UI",10),AccessibleName=n},24,y,480,28);}
    public Window(){
        AutoScaleMode=AutoScaleMode.None;using(Graphics g=CreateGraphics())k=g.DpiX/96f;
        Text="Gunvari Collection + Time Crisis: English Patcher";BackColor=BG;ForeColor=TX;ClientSize=new Size(Z(660),Z(500));FormBorderStyle=FormBorderStyle.FixedSingle;MaximizeBox=false;StartPosition=FormStartPosition.CenterScreen;AllowDrop=true;
        using(Stream s=Engine.Res("icon"))Icon=new Icon(s);
        Put(new PictureBox{Image=Image.FromStream(Engine.Res("logo")),SizeMode=PictureBoxSizeMode.Zoom,BackColor=BG},16,10,160,160);
        Head();
        src=Box("Your Japanese ISO",218);pick=Btn("Choose ISO...",Color.FromArgb(44,50,110),516,217,120,28);
        dst=Box("English ISO to create",290);save=Btn("Change...",Color.FromArgb(44,50,110),516,289,120,28);
        go=Btn("Create English ISO",PK,24,340,612,46);go.Font=new Font("Segoe UI",13,FontStyle.Bold);
        bar=Put(new Bar(),24,400,612,12);status=Lab("Choose your ISO to begin. You can also drop it onto this window.",10,TX,FontStyle.Regular,24,420,612,44);
        Lab("Your original ISO is never changed. Unofficial and free; not connected with Namco or Sony.",8.5f,Color.FromArgb(150,160,195),FontStyle.Regular,24,472,612,20);
        pick.Click+=delegate{using(var d=new OpenFileDialog{Title="Choose your Japanese ISO",Filter="PS2 disc image (*.iso)|*.iso|All files|*.*"})if(d.ShowDialog(this)==DialogResult.OK)SetSource(d.FileName);};
        save.Click+=delegate{using(var d=new SaveFileDialog{Title="Save the English ISO as",Filter="PS2 disc image (*.iso)|*.iso",FileName=dst.Text==""?NAME+".iso":Path.GetFileName(dst.Text)}){if(dst.Text!="")d.InitialDirectory=Path.GetDirectoryName(dst.Text);if(d.ShowDialog(this)==DialogResult.OK){dst.Text=d.FileName;Ready();}}};
        go.Click+=delegate{if(busy){cancel=true;go.Enabled=false;status.Text="Stopping...";}else Start();};
        DragEnter+=delegate(object o,DragEventArgs e){if(!busy&&e.Data.GetDataPresent(DataFormats.FileDrop))e.Effect=DragDropEffects.Copy;};
        DragDrop+=delegate(object o,DragEventArgs e){var f=(string[])e.Data.GetData(DataFormats.FileDrop);if(!busy&&f.Length>0&&File.Exists(f[0]))SetSource(f[0]);};
        FormClosing+=delegate(object o,FormClosingEventArgs e){if(busy){e.Cancel=true;leave=true;cancel=true;go.Enabled=false;status.Text="Stopping...";}};
        Ready();ActiveControl=pick;
    }
    const string NAME="Point Blank Collection + Time Crisis (English)";
    void Head(){
        Lab("Gunvari Collection + Time Crisis",20,Color.White,FontStyle.Bold,186,42,470,42);Lab("English patch for PlayStation 2",13,CY,FontStyle.Bold,188,88,460,28);Lab("Translated by Sense Makes None   v1.0",10,Color.FromArgb(255,120,250),FontStyle.Regular,189,118,460,24);
        Lab("1.  Your original Japanese ISO",11,CY,FontStyle.Bold,22,188,500,26);Lab("2.  Where to save the English ISO",11,CY,FontStyle.Bold,22,260,500,26);}
    public void SetSource(string f){src.Text=f;string d=Path.GetDirectoryName(Path.GetFullPath(f)),o=Path.Combine(d,NAME+".iso");for(int n=2;File.Exists(o);n++)o=Path.Combine(d,NAME+" "+n+".iso");dst.Text=o;bar.Value=0;Say("Ready. Press the button to start. It can take a few minutes.",TX);Ready();}
    void Say(string t,Color c){status.ForeColor=c;status.Text=t;}
    void Ready(){pick.Enabled=save.Enabled=!busy;go.Enabled=src.Text!=""&&dst.Text!="";go.BackColor=go.Enabled?PK:Color.FromArgb(60,30,75);go.Text=busy?"Cancel":"Create English ISO";}
    public void Start(){
        busy=true;cancel=false;bar.Value=0;Say("Starting...",TX);Ready();string a=src.Text,b=dst.Text;int last=-1;
        var t=new Thread(delegate(){string m;Color c=Color.FromArgb(255,170,120);bool ok=false;
            try{Engine.Run(a,b,delegate(string x,int v){if(v!=last){last=v;BeginInvoke((Action)delegate{if(!cancel){bar.Value=v;status.Text=x+" "+v+"%";}});}},delegate{return cancel;});ok=true;c=Color.FromArgb(130,255,170);m="Done! Your English ISO is ready and passed its check:\n"+Path.GetFileName(b);}
            catch(OperationCanceledException){m="Cancelled. The unfinished file was removed.";}
            catch(PatchError e){m=e.Message;}
            catch(UnauthorizedAccessException){m="Windows won't allow saving there. Choose another folder, such as Documents.";}
            catch(IOException e){m="A file couldn't be read or saved. A FAT32 drive or stick can't hold a file this large.\n"+e.Message;}
            catch(Exception e){m="Something went wrong: "+e.Message;}
            BeginInvoke((Action)delegate{busy=false;if(!ok)bar.Value=0;Say(m,c);Ready();if(leave)Close();});});
        t.IsBackground=true;t.Start();
    }
    [STAThread]public static void Main_(){SetProcessDPIAware();Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);Application.Run(new Window());}
}
public static class Program{[STAThread]public static void Main(){Window.Main_();}}
