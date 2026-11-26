param(
  [Parameter(Mandatory=$true)][string]$OutDir,
  [ValidateSet("stand", "forward")][string]$Mode = "stand",
  [int]$Frames = 30,
  [int]$IntervalMs = 70
)

$ErrorActionPreference = "Stop"
$CmdPath = "D:\Game\RosOfflineReborn\tools\logs\WJ_CMD.txt"
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class JumpFrameShot {
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int cmd);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint flags);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
}
"@

$p = Get-Process ros -ErrorAction SilentlyContinue |
  Where-Object { $_.MainWindowHandle -ne 0 } |
  Select-Object -First 1
if (-not $p) { throw "visible ros.exe window not found" }
$h = $p.MainWindowHandle
[JumpFrameShot]::ShowWindow($h, 9) | Out-Null
[JumpFrameShot]::SetForegroundWindow($h) | Out-Null
Start-Sleep -Milliseconds 300

$r = New-Object JumpFrameShot+RECT
[JumpFrameShot]::GetWindowRect($h, [ref]$r) | Out-Null
$w = $r.Right - $r.Left
$ht = $r.Bottom - $r.Top
if ($w -le 0 -or $ht -le 0) { throw "invalid window rectangle ${w}x${ht}" }
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
Get-ChildItem -Path $OutDir -Filter "frame_*.png" -ErrorAction SilentlyContinue | Remove-Item -Force

Set-Content -Path $CmdPath -Value "" -NoNewline
Start-Sleep -Milliseconds 250
$launch = if ($Mode -eq "forward") { "W,SPACE" } else { "SPACE" }
$airborne = if ($Mode -eq "forward") { "W" } else { "" }
Set-Content -Path $CmdPath -Value $launch -NoNewline
$clock = [Diagnostics.Stopwatch]::StartNew()
$releasedSpace = $false
$releasedAll = $false

try {
  for ($i = 0; $i -lt $Frames; $i++) {
    $elapsed = [int]$clock.ElapsedMilliseconds
    if (-not $releasedSpace -and $elapsed -ge 140) {
      Set-Content -Path $CmdPath -Value $airborne -NoNewline
      $releasedSpace = $true
    }
    if (-not $releasedAll -and $elapsed -ge 1750) {
      Set-Content -Path $CmdPath -Value "" -NoNewline
      $releasedAll = $true
    }

    $bmp = New-Object System.Drawing.Bitmap $w, $ht
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $hdc = $g.GetHdc()
    $ok = [JumpFrameShot]::PrintWindow($h, $hdc, 2)
    $g.ReleaseHdc($hdc)
    if (-not $ok) {
      $g.CopyFromScreen($r.Left, $r.Top, 0, 0,
        (New-Object System.Drawing.Size($w, $ht)))
    }
    $name = Join-Path $OutDir ("frame_{0:D3}_{1:D4}ms.png" -f $i, $elapsed)
    $bmp.Save($name, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    Start-Sleep -Milliseconds $IntervalMs
  }
}
finally {
  Set-Content -Path $CmdPath -Value "" -NoNewline
}
Write-Output "captured mode=$Mode frames=$Frames intervalMs=$IntervalMs size=${w}x${ht} pid=$($p.Id) out=$OutDir"
