Add-Type @"
using System;using System.Text;using System.Collections.Generic;using System.Runtime.InteropServices;
public class W{public delegate bool P(IntPtr h,IntPtr l);[DllImport("user32.dll")]public static extern bool EnumWindows(P p,IntPtr l);[DllImport("user32.dll")]public static extern uint GetWindowThreadProcessId(IntPtr h,out uint p);[DllImport("user32.dll",CharSet=CharSet.Unicode)]public static extern int GetWindowText(IntPtr h,StringBuilder s,int n);[DllImport("user32.dll")]public static extern bool IsWindowVisible(IntPtr h);
public static List<string> L(uint q){var r=new List<string>();EnumWindows((h,l)=>{uint p;GetWindowThreadProcessId(h,out p);if(p==q&&IsWindowVisible(h)){var s=new StringBuilder(300);GetWindowText(h,s,300);if(s.Length>0)r.Add(s.ToString());}return true;},IntPtr.Zero);return r;}}
"@
$c=Get-Process cs2 -ErrorAction SilentlyContinue; if($c){$c|%{[W]::L($_.Id)}}else{'cs2 is not running'}
