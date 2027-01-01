Add-Type @"
using System;
using System.Text;
using System.Runtime.InteropServices;
public class Win32Menu {
  [DllImport("user32.dll")] public static extern IntPtr GetMenu(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern IntPtr GetSubMenu(IntPtr hMenu, int nPos);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetMenuItemCount(IntPtr hMenu);
  [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetMenuString(IntPtr hMenu, uint uIDItem, StringBuilder lpString, int cchMax, uint uFlag);
  [DllImport("user32.dll")] public static extern uint GetMenuItemID(IntPtr hMenu, int nPos);
}
"@
$p = Get-Process Tool32 -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $p) { Write-Output "NO_TOOL32"; exit 1 }
$h = $p.MainWindowHandle
Write-Output ("HWND={0} TITLE={1}" -f $h, $p.MainWindowTitle)
function Dump($menu, $indent) {
  $n = [Win32Menu]::GetMenuItemCount($menu)
  for ($i=0; $i -lt $n; $i++) {
    $sb = New-Object System.Text.StringBuilder 256
    [void][Win32Menu]::GetMenuString($menu, [uint32]$i, $sb, 256, 0x400)
    $sub = [Win32Menu]::GetSubMenu($menu, $i)
    $id = [Win32Menu]::GetMenuItemID($menu, $i)
    Write-Output ("{0}[{1}] id={2} sub={3} text={4}" -f $indent, $i, $id, [bool]$sub, $sb.ToString())
    if ($sub -ne [IntPtr]::Zero) { Dump $sub ($indent + "  ") }
  }
}
$m = [Win32Menu]::GetMenu($h)
if ($m -eq [IntPtr]::Zero) { Write-Output "NO_MENU" } else { Dump $m "" }
