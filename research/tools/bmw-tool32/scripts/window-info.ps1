Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class WinInfo {
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT r);
  [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr hWnd, out RECT r);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr hWnd, ref POINT p);
  public struct POINT { public int X, Y; }
}
"@
$p = Get-Process Tool32 -ErrorAction SilentlyContinue | Select-Object -First 1
$h = $p.MainWindowHandle
$r = New-Object WinInfo+RECT
[void][WinInfo]::GetWindowRect($h, [ref]$r)
$c = New-Object WinInfo+RECT
[void][WinInfo]::GetClientRect($h, [ref]$c)
$pt = New-Object WinInfo+POINT
[void][WinInfo]::ClientToScreen($h, [ref]$pt)
$s = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
Write-Output ("SCREEN={0}x{1} WINDOW={2},{3}..{4},{5} CLIENT={6}x{7} CLIENT_ORIGIN={8},{9}" -f $s.Width,$s.Height,$r.Left,$r.Top,$r.Right,$r.Bottom,$c.Right,$c.Bottom,$pt.X,$pt.Y)
