# SPDX-FileCopyrightText: 2026 dtwinuz and bitg contributors
#
# SPDX-License-Identifier: MIT OR Apache-2.0

<#
.SYNOPSIS
  bitg IME'ning haqiqiy Windows sinovi: tugmalar SendInput bilan bosiladi, natija matn maydonidan o'qiladi.

  FAQAT CI VM'da (GitHub Actions, windows-latest). Lokal kompyuterda ishga tushirma: SendInput tugmalari
  fokusdagi har qanday oynaga ketadi. Skript CI muhitini tekshiradi va aks holda to'xtaydi.

.PARAMETER Ui
  wpf      — WPF TextBox (TSF'ni o'zi qo'llaydi)
  winforms — WinForms TextBox (Win32 EDIT, IMM32/CUAS orqali)

.EXAMPLE
  powershell -File tools/e2e/tsf-e2e.ps1 -Ui wpf -Out result-wpf.txt
  C:\Windows\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -File tools/e2e/tsf-e2e.ps1 -Ui wpf   # 32-bit DLL
#>
param(
    [ValidateSet('wpf', 'winforms')][string]$Ui = 'wpf',
    [string]$Out = (Join-Path ([IO.Path]::GetTempPath()) "bitg-e2e-$Ui.txt")
)
$ErrorActionPreference = 'Stop'
if ($env:GITHUB_ACTIONS -ne 'true') { throw "Faqat CI VM uchun (SendInput). GITHUB_ACTIONS=true emas." }

Add-Type -AssemblyName PresentationFramework, System.Windows.Forms
Add-Type -TypeDefinition @'
using System; using System.Runtime.InteropServices;
[ComImport, Guid("71c6e74c-0f28-11d8-a82a-00065b84435c"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface ITfInputProcessorProfileMgr {
    [PreserveSig] int ActivateProfile(uint type, ushort langid, ref Guid clsid, ref Guid profile, IntPtr hkl, uint flags);
}
public static class E2e {
    [StructLayout(LayoutKind.Sequential)] public struct MOUSEINPUT { public int dx, dy; public uint mouseData, dwFlags, time; public IntPtr extra; }
    [StructLayout(LayoutKind.Sequential)] public struct KEYBDINPUT { public ushort wVk, wScan; public uint dwFlags, time; public IntPtr extra; }
    [StructLayout(LayoutKind.Explicit)] public struct U { [FieldOffset(0)] public MOUSEINPUT mi; [FieldOffset(0)] public KEYBDINPUT ki; }
    [StructLayout(LayoutKind.Sequential)] public struct INPUT { public uint type; public U u; }
    [DllImport("user32.dll", SetLastError = true)] static extern uint SendInput(uint n, INPUT[] inputs, int size);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
    [DllImport("user32.dll")] static extern bool AttachThreadInput(uint a, uint b, bool attach);
    [DllImport("user32.dll")] static extern bool BringWindowToTop(IntPtr h);
    [DllImport("user32.dll")] static extern short GetAsyncKeyState(int vk);
    [DllImport("kernel32.dll")] static extern uint GetCurrentThreadId();
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetClassName(IntPtr h, System.Text.StringBuilder s, int n);

    // Oldindagi oyna kimniki va qaysi tugmalar bosilib qolgan (fokus olinmasa sababi logda ko'rinsin).
    public static string Diag() {
        var h = GetForegroundWindow(); uint pid = 0; var cls = new System.Text.StringBuilder(128); var name = "?";
        if (h != IntPtr.Zero) { GetWindowThreadProcessId(h, out pid); GetClassName(h, cls, 128); }
        try { name = System.Diagnostics.Process.GetProcessById((int)pid).ProcessName; } catch (Exception) { }
        var keys = "";
        for (int vk = 1; vk < 255; vk++) if (GetAsyncKeyState(vk) < 0) keys += " 0x" + vk.ToString("x");
        return "fg=" + name + " class=" + cls + " keys down:" + (keys == "" ? " none" : keys);
    }
    // Windows oldinga chiqarishni rad etsa (foreground lock): oldindagi oyna oqimiga ulanib so'raladi.
    public static bool Front(IntPtr h) {
        if (SetForegroundWindow(h) && GetForegroundWindow() == h) return true;
        uint pid; uint other = GetWindowThreadProcessId(GetForegroundWindow(), out pid); uint me = GetCurrentThreadId();
        bool at = other != 0 && other != me && AttachThreadInput(me, other, true);
        BringWindowToTop(h); SetForegroundWindow(h);
        if (at) AttachThreadInput(me, other, false);
        return GetForegroundWindow() == h;
    }

    public static int ActivateBitg() {
        var t = Type.GetTypeFromCLSID(new Guid("33C53A50-F456-4884-B049-85FD643ECFED"));
        var pm = (ITfInputProcessorProfileMgr)Activator.CreateInstance(t);
        var clsid = new Guid("e37d4f70-f82a-435e-af8b-82e264391062");
        var prof = new Guid("bed48fc8-8690-4712-bbe0-1fd3284ce7b7");
        return pm.ActivateProfile(1, 0x0443, ref clsid, ref prof, IntPtr.Zero, 0x10000000);
    }
    // Skan-kod bilan (IME lParam'da skan-kodni ko'radi). ext — kengaytirilgan (o'ng Alt).
    public static uint Scan(ushort scan, bool up, bool ext) {
        var i = new INPUT { type = 1 };
        i.u.ki.wScan = scan;
        i.u.ki.dwFlags = 0x8u | (up ? 0x2u : 0u) | (ext ? 0x1u : 0u);
        return SendInput(1, new[] { i }, Marshal.SizeOf(typeof(INPUT)));
    }
}
'@

# --- US tartibi: belgi -> skan-kod (katta harf = Shift) ---
$scan = @{}
$digits = @(0x29, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08, 0x09, 0x0A, 0x0B, 0x0C, 0x0D)
$i = 0; foreach ($c in '`1234567890-='.ToCharArray()) { $scan[[string]$c] = $digits[$i]; $i++ }
$i = 0; foreach ($c in 'qwertyuiop[]'.ToCharArray()) { $scan[[string]$c] = 0x10 + $i; $i++ }
$i = 0; foreach ($c in "asdfghjkl;'".ToCharArray()) { $scan[[string]$c] = 0x1E + $i; $i++ }
$i = 0; foreach ($c in 'zxcvbnm,./'.ToCharArray()) { $scan[[string]$c] = 0x2C + $i; $i++ }
$scan[' '] = 0x39
$shifted = @{ '{' = '['; '}' = ']'; ':' = ';'; '"' = "'" }
$SHIFT = 0x2A; $RALT = 0x38; $BACK = 0x0E; $ENTER = 0x1C

function Tap([int]$s) { [void][E2e]::Scan($s, $false, $false); [void][E2e]::Scan($s, $true, $false) }
function TypeKeys([string]$keys) {
    foreach ($ch in $keys.ToCharArray()) {
        $c = [string]$ch
        $up = ($c -cmatch '[A-Z]') -or $shifted.ContainsKey($c)
        $base = if ($shifted.ContainsKey($c)) { $shifted[$c] } else { $c.ToLower() }
        $s = $scan[$base]
        if ($null -eq $s) { throw "skan-kod yo'q: $c" }
        if ($up) { [void][E2e]::Scan($SHIFT, $false, $false) }
        Tap $s
        if ($up) { [void][E2e]::Scan($SHIFT, $true, $false) }
    }
}
function AltGr([string]$key) {
    [void][E2e]::Scan($RALT, $false, $true); Tap $scan[$key]; [void][E2e]::Scan($RALT, $true, $true)
}

# --- Sozlamalar: IME %APPDATA%\bitg ni sekundiga bir marta tekshiradi ---
$cfgDir = Join-Path $env:APPDATA 'bitg'
New-Item -ItemType Directory -Force $cfgDir | Out-Null
function Settings([hashtable]$s) {
    # undo_remember standart holatda 0; e2e istisnoga yozish yo'lini ham tekshirishi uchun 1.
    $v = @{ enabled = 1; auto_convert = 1; keymap = 0; layout = 'tilmoch'; undo_backspace = 1; undo_remember = 1; fallback = 1 }
    foreach ($k in $s.Keys) { $v[$k] = $s[$k] }
    $text = ($v.GetEnumerator() | ForEach-Object { "$($_.Key)=$($_.Value)" }) -join "`n"
    [IO.File]::WriteAllText((Join-Path $cfgDir 'settings.ini'), "$text`ndisabled_apps=`n")
}
Remove-Item (Join-Path $cfgDir 'exceptions.txt') -ErrorAction SilentlyContinue
Settings @{}

# --- Matn maydoni ---
if ($Ui -eq 'wpf') {
    $win = New-Object System.Windows.Window
    $win.Title = "bitg e2e $Ui"; $win.Width = 600; $win.Height = 160
    $tb = New-Object System.Windows.Controls.TextBox
    $tb.FontSize = 20
    $win.Content = $tb
} else {
    $win = New-Object System.Windows.Forms.Form
    $win.Text = "bitg e2e $Ui"; $win.Width = 600; $win.Height = 160
    $tb = New-Object System.Windows.Forms.TextBox
    $tb.Dock = 'Fill'; $tb.Font = New-Object System.Drawing.Font('Segoe UI', 14)
    $win.Controls.Add($tb)
}
$log = New-Object System.Collections.Generic.List[string]
$bits = if ([Environment]::Is64BitProcess) { 'x64' } else { 'x86' }
$log.Add("ui=$Ui process=$bits")
function ClearBox { $tb.Clear() }
function Check([string]$name, [string]$want) {
    $got = $tb.Text
    if ($got -ceq $want) { $log.Add("PASS $name") } else { $log.Add("FAIL $name got=[$got] want=[$want]") }
}
function Focus {
    if ($Ui -eq 'wpf') {
        $win.Activate() | Out-Null
        $h = (New-Object System.Windows.Interop.WindowInteropHelper $win).Handle
    } else {
        $win.Activate()
        $h = $win.Handle
    }
    $before = [E2e]::Diag()
    $ok = [E2e]::Front($h)
    $tb.Focus() | Out-Null
    $log.Add("foreground=$ok (before: $before)")
}

# Har qadam 350 ms. $w — kutish; sozlama o'zgargach 4 ta (IME uni >1 s da qayta o'qiydi),
# keyin "a" + bo'shliq — IME yangi sozlamani shu tugmada oladi (AltGr ham shunda), bo'shliq so'zni yopadi:
# ClearBox matnni tugmasiz tozalaydi va zaxira yo'l (Win32 EDIT) buni ko'rmaydi.
$w = { }
$steps = @(
    { Focus },
    { $log.Add("ActivateProfile hr=0x{0:x}" -f [E2e]::ActivateBitg()) },
    { Focus }, $w,
    # 1) Avto o'girish: probeldan keyin so'z yangi alifboga
    { ClearBox }, { TypeKeys 'shahar ' }, $w, { Check 'auto: shahar' 'şahar ' },
    # 2) Darhol Backspace: asl so'z qaytadi va (undo_remember=1) istisnoga qo'shiladi
    { Tap $BACK }, $w, { Check 'undo: backspace restores' 'shahar' },
    {
        $ex = Join-Path $cfgDir 'exceptions.txt'
        $has = (Test-Path $ex) -and ((Get-Content $ex -Encoding UTF8) -contains 'shahar')
        $log.Add($(if ($has) { 'PASS undo: added to exceptions.txt' } else { 'FAIL undo: exceptions.txt has no shahar' }))
    },
    { TypeKeys ' ' }, $w, { Check 'undo: exception kept on next space' 'shahar ' },
    # 3) Inglizcha so'z o'zgarmaydi
    # Tez yozish: bitta tikda hammasi navbatda — keyingi harflar IME tahriridan oldin turadi.
    # Inglizcha so'zdan oldin: kontekst ("check" dan keyingi so'z) natijaga ta'sir qilmasin.
    { ClearBox }, { TypeKeys 'shoshma ok ' }, $w, $w, { Check 'typed ahead: shoshma ok' 'şoşma ok ' },
    { ClearBox }, { TypeKeys 'check ' }, $w, { Check 'english word kept' 'check ' },
    # Enter (chat dasturida xabarni yuboradi): oxirgi so'z Enter'dan oldin o'giriladi. Bir qatorli maydon
    # Enter'ni yozmaydi — matnda faqat o'girilgan so'z qoladi.
    { ClearBox }, { TypeKeys 'choy' }, { Tap $ENTER }, $w, $w, { Check 'enter: last word converted' 'çoy' },
    { TypeKeys ' ' }, $w,
    # 4) Tilmoch tartibi (avto o'chiq)
    { Settings @{ keymap = 1; layout = 'tilmoch'; auto_convert = 0 } }, $w, $w, $w, $w,
    { TypeKeys 'a ' }, $w,
    { ClearBox }, { TypeKeys "[;'" }, $w, { Check 'keymap: tilmoch letters' 'öşç' },
    { ClearBox }, { TypeKeys '{' }, $w, { Check 'keymap: shift level' 'Ö' },
    { ClearBox }, { AltGr '[' }, $w, { Check 'keymap: altgr level' '[' },
    { ClearBox }, { TypeKeys 'shahar ' }, $w, { Check 'keymap: auto off keeps sh' 'shahar ' },
    # 5) Kirill tartibi: avto yoqiq — yangi lotinga, o'chiq — kirill qoladi (x j q = ch o y)
    { Settings @{ keymap = 1; layout = 'kirill'; auto_convert = 1 } }, $w, $w, $w, $w,
    { TypeKeys 'a ' }, $w,
    { ClearBox }, { TypeKeys 'xjq ' }, $w, { Check 'kirill: auto on -> coy' 'çoy ' },
    { Settings @{ keymap = 1; layout = 'kirill'; auto_convert = 0 } }, $w, $w, $w, $w,
    { TypeKeys 'a ' }, $w,
    { ClearBox }, { TypeKeys 'xjq ' }, $w, { Check 'kirill: auto off stays cyrillic' 'чой ' },
    # 6) Tartib o'chiq — tugmalar odatdagidek
    { Settings @{ keymap = 0; auto_convert = 1 } }, $w, $w, $w, $w,
    { TypeKeys 'a ' }, $w,
    { ClearBox }, { TypeKeys '[x]' }, $w, { Check 'keymap off: plain keys' '[x]' }
)
# 7) Maxfiy maydon (#26): email input scope'li yangi maydonda so'z o'zgarmaydi, oddiy maydonda yana o'giriladi.
# Yangi TextBox — yangi TSF hujjati, IME maydon turini qaytadan o'qiydi.
function NewBox([string]$scopeName) {
    $script:tb = New-Object System.Windows.Controls.TextBox
    $script:tb.FontSize = 20
    if ($scopeName) {
        $is = New-Object System.Windows.Input.InputScope
        $n = New-Object System.Windows.Input.InputScopeName
        $n.NameValue = $scopeName
        $is.Names.Add($n)
        $script:tb.InputScope = $is
    }
    $win.Content = $script:tb
}
if ($Ui -eq 'wpf') {
    $steps += @(
        # ("shahar" bu yerda ishlatilmaydi: yuqorida istisnoga qo'shilgan)
        # Belgilab probel: matn o'chmaydi, o'rnida o'giriladi; ikkinchi probel oddiy probel
        { $tb.Text = "eski shamol choy, please check"; $tb.SelectAll() }, $w, { TypeKeys ' ' }, $w,
        { Check 'select+space: converted in place' 'eski şamol çoy, please check' },
        { TypeKeys ' ' }, $w, { Check 'select+space: second space is plain' 'eski şamol çoy, please check ' },
        { $tb.Text = "bir shamol ikki shamol"; $tb.Select(4, 6) }, $w, { TypeKeys ' ' }, $w,
        { Check 'select+space: only the selection' 'bir şamol ikki shamol' },
        { $tb.Text = "salom dunyo"; $tb.Select(5, 6) }, $w, { TypeKeys ' ' }, $w,
        { Check 'select+space: nothing to convert, plain space' 'salom ' },
        # Belgilab Enter: xuddi shunday, yangi qator yozilmaydi (AcceptsReturn yoqiq), keyingi Enter oddiy
        { $tb.AcceptsReturn = $true; $tb.Text = 'eski shamol choy'; $tb.SelectAll() }, $w, { Tap $ENTER }, $w,
        { Check 'select+enter: converted in place' 'eski şamol çoy' },
        { Tap $ENTER }, $w, { Check 'select+enter: second enter is plain' "eski şamol çoy`r`n" },
        # Yozib, darhol belgilab Enter: oxirgi so'zni o'girish yo'li (enter_ready) aralashmaydi
        { ClearBox }, { TypeKeys 'salom choy' }, $w, { $tb.SelectAll() }, $w, { Tap $ENTER }, $w,
        { Check 'select+enter: right after typing' 'salom çoy' },
        { $tb.Text = "salom dunyo"; $tb.Select(5, 6) }, $w, { Tap $ENTER }, $w,
        { Check 'select+enter: nothing to convert, plain enter' "salom`r`n" },
        # So'z tuzatilib, keyin probel yoki Enter (kursor o'rni dasturdan o'qiladi)
        { ClearBox }, { TypeKeys 'shaol' }, $w, { $tb.CaretIndex = 3 }, $w, { TypeKeys 'm' }, $w,
        { $tb.CaretIndex = 6 }, $w, { TypeKeys ' ' }, $w, $w, { Check 'edited, space' 'şamol ' },
        { ClearBox }, { TypeKeys 'shaol' }, $w, { $tb.CaretIndex = 3 }, $w, { TypeKeys 'm' }, $w,
        { Tap $ENTER }, $w, $w, { Check 'edited, enter inside the word' "şam`r`nol" },
        { NewBox 'EmailSmtpAddress' }, $w, { Focus }, $w,
        { $tb.Text = 'shahar'; $tb.SelectAll() }, $w, { TypeKeys ' ' }, $w,
        { Check 'select+space: email field untouched' ' ' }, { ClearBox }, $w,
        { TypeKeys 'choy ' }, $w, { Check 'sensitive: email field untouched' 'choy ' },
        { NewBox '' }, $w, { Focus }, $w,
        { TypeKeys 'choy ' }, $w, { Check 'sensitive: plain field converts again' 'çoy ' }
    )
}
# 8) Win32 parol maydoni (#41, WinForms UseSystemPasswordChar = ES_PASSWORD): zaxira yo'l so'zni qayta yozmaydi.
# Oldin va keyin oddiy maydonda nazorat so'zi o'giriladi — bitg shu oynada faol, sinov bekorga o'tmaydi.
function NewFormsBox([bool]$password) {
    $old = $script:tb
    $script:tb = New-Object System.Windows.Forms.TextBox
    $script:tb.Dock = 'Fill'; $script:tb.Font = New-Object System.Drawing.Font('Segoe UI', 14)
    $script:tb.UseSystemPasswordChar = $password
    $win.Controls.Remove($old); $old.Dispose()
    $win.Controls.Add($script:tb)
}
# Yangi HWND fokus olganda Windows thread'ning standart klaviatura profilini qaytaradi (tsf.log: deactivate) —
# qt-e2e.py dagidek bitg har yangi maydonda qayta yoqiladi.
$reactivate = { $log.Add("ActivateProfile box hr=0x{0:x}" -f [E2e]::ActivateBitg()) }
if ($Ui -eq 'winforms') {
    $steps += @(
        { NewFormsBox $false }, $w, { Focus }, $reactivate, { Focus }, $w,
        { TypeKeys 'choy ' }, $w, $w, { Check 'password box: plain box converts before' 'çoy ' },
        { NewFormsBox $true }, $w, { Focus }, $reactivate, { Focus }, $w,
        { TypeKeys 'choy shoshma ' }, $w, $w, $w, { Check 'password box: UseSystemPasswordChar untouched' 'choy shoshma ' },
        { NewFormsBox $false }, $w, { Focus }, $reactivate, { Focus }, $w,
        { TypeKeys 'choy ' }, $w, $w, { Check 'password box: plain box converts after' 'çoy ' }
    )
}

$script:k = 0
$tick = {
    if ($script:k -lt $steps.Count) {
        try { & $steps[$script:k] } catch { $log.Add("ERROR step $($script:k): $_") }
        $script:k++
    } else {
        $script:timer.Stop()
        [IO.File]::WriteAllLines($Out, $log, (New-Object Text.UTF8Encoding $false))
        $win.Close()
    }
}
if ($Ui -eq 'wpf') {
    $win.Add_ContentRendered({
            $script:timer = New-Object System.Windows.Threading.DispatcherTimer
            $script:timer.Interval = [TimeSpan]::FromMilliseconds(350)
            $script:timer.Add_Tick($tick)
            $script:timer.Start()
        })
    $win.ShowDialog() | Out-Null
} else {
    $win.Add_Shown({
            $script:timer = New-Object System.Windows.Forms.Timer
            $script:timer.Interval = 350
            $script:timer.Add_Tick($tick)
            $script:timer.Start()
        })
    [System.Windows.Forms.Application]::Run($win)
}

Get-Content $Out -Encoding UTF8 | ForEach-Object { Write-Host $_ }
if (Select-String -Path $Out -Pattern '^(FAIL|ERROR)' -Quiet) { exit 1 }
