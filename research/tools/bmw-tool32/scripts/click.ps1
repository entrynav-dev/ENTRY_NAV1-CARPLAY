param([int]$X, [int]$Y)
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class MouseClick {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int X, int Y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint flags, uint dx, uint dy, uint data, UIntPtr extra);
}
"@
[void][MouseClick]::SetCursorPos($X, $Y)
Start-Sleep -Milliseconds 150
[MouseClick]::mouse_event(0x0002, 0, 0, 0, [UIntPtr]::Zero)
Start-Sleep -Milliseconds 80
[MouseClick]::mouse_event(0x0004, 0, 0, 0, [UIntPtr]::Zero)
Write-Output ("CLICK {0},{1}" -f $X, $Y)
