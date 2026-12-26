# Presses Cancel on "wxWidgets Debug Alert" windows of scripts that this run started, so that a
# reviewer's KiCad script does not wait for a person. Cancel means: ignore further warnings, go on.
# Only KiCad's own python.exe with this run's folder in its command line is touched, never the KiCad
# program itself. Other alerts are only logged.
param([int]$Minutes = 115, [string]$Folder = 'preorder*2026-12-25b')

Add-Type @'
using System; using System.Text; using System.Collections.Generic; using System.Runtime.InteropServices;
public class AlertFix {
  public delegate bool CB(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(CB c, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumChildWindows(IntPtr p, CB c, IntPtr l);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint p);
  [DllImport("user32.dll")] static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  static string T(IntPtr h){ var s=new StringBuilder(4000); GetWindowText(h,s,4000); return s.ToString(); }
  public static List<string> Find(){ var o=new List<string>();
    EnumWindows((h,l)=>{ if(IsWindowVisible(h)&&T(h)=="wxWidgets Debug Alert"){ uint p; GetWindowThreadProcessId(h,out p); o.Add(p+"|"+h.ToInt64()); } return true; },IntPtr.Zero); return o; }
  public static string Cancel(long w){ string text="";
    EnumChildWindows(new IntPtr(w),(c,m)=>{ var t=T(c); if(t=="Abbrechen"||t=="Cancel") PostMessage(c,0x00F5,IntPtr.Zero,IntPtr.Zero); else if(t.Length>20) text=t; return true; },IntPtr.Zero); return text; }
}
'@

$end = (Get-Date).AddMinutes($Minutes)
$seen = @{}
while ((Get-Date) -lt $end) {
    foreach ($entry in [AlertFix]::Find()) {
        $id, $window = $entry.Split('|')
        $process = Get-CimInstance Win32_Process -Filter "ProcessId=$id"
        $mine = $process.Name -eq 'python.exe' -and $process.CommandLine -like "*$Folder*"
        if ($mine) {
            $text = [AlertFix]::Cancel([long]$window) -replace '\s+', ' '
            "$(Get-Date -Format 'HH:mm:ss') pressed Cancel for process ${id}: $text"
        } elseif (-not $seen[$entry]) {
            $seen[$entry] = $true
            "$(Get-Date -Format 'HH:mm:ss') left alone, not of this run: process $id $($process.Name)"
        }
    }
    Start-Sleep -Seconds 15
}
"$(Get-Date -Format 'HH:mm:ss') end"
