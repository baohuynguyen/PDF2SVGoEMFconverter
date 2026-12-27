using System;
using System.Diagnostics;
using System.IO;
using System.Windows.Forms;

class Launcher {
    [STAThread]
    static int Main(string[] args) {
        try {
            string home = AppDomain.CurrentDomain.BaseDirectory;
            string bin = Path.Combine(home, "Inkscape", "bin");
            string temp = Directory.CreateDirectory(Path.Combine(home, ".runtime")).FullName;
            string script = Path.Combine(home, "app.pyw");
            if (!File.Exists(script) || !File.Exists(Path.Combine(bin, "inkscape.exe")))
                throw new IOException("Extract the entire portable package before starting.");
            var info = new ProcessStartInfo(Path.Combine(bin, "pythonw.exe"));
            info.WorkingDirectory = home;
            info.UseShellExecute = false;
            info.Arguments = "-E -s -B -X utf8 \"" + script + "\"";
            foreach (string arg in args)
                info.Arguments += " \"" + Path.GetFullPath(arg).TrimEnd('\\') + "\"";
            foreach (string name in new string[] {"TEMP","TMP","TMPDIR","XDG_CACHE_HOME","XDG_DATA_HOME","XDG_CONFIG_HOME"})
                info.EnvironmentVariables[name] = temp;
            info.EnvironmentVariables["TCL_LIBRARY"] = Path.Combine(home,"Inkscape","lib","tcl8.6");
            info.EnvironmentVariables["TK_LIBRARY"] = Path.Combine(home,"Inkscape","lib","tk8.6");
            info.EnvironmentVariables["PATH"] = bin + ";" + Environment.SystemDirectory + ";" + Environment.GetEnvironmentVariable("SystemRoot");
            using (Process p = Process.Start(info)) {
                p.WaitForExit();
                if (p.ExitCode != 0) throw new Exception("Startup failed. Run Run.cmd to see the Python error.");
            }
            return 0;
        } catch (Exception e) {
            MessageBox.Show(e.Message, "PDF to SVG / EMF", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
    }
}
