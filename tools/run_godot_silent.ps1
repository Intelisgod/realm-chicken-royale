<#
.SYNOPSIS
Runs Godot 4.8 with full Vulkan GPU acceleration completely invisibly in an isolated Win32 desktop
(kernel-isolated via CreateDesktopW + STARTUPINFO.lpDesktop: zero popup window, zero flash,
zero taskbar icon, zero focus steal, zero mouse grab, zero audio).

.DESCRIPTION
Creates an isolated, non-displayed Win32 desktop (`RcrSilentDesk_<id>`) via `CreateDesktopW`
without ever calling `SwitchDesktop`, and spawns Godot directly into that desktop via
`CreateProcessW` (`STARTUPINFO.lpDesktop`) with `--audio-driver Dummy --single-window`,
`--resolution <W>x<H>`, `RCR_SILENT_RUN=1`, and redirected UTF-8 stdout/stderr pipes.
Because the process runs on a separate desktop object, Windows never displays any window,
splash, or focus change on the user's active desktop.
#>
param(
	[Parameter(Mandatory = $true)]
	[string]$GodotExe,
	[Parameter(Mandatory = $true)]
	[string]$ProjectPath,
	[int]$Width = 1920,
	[int]$Height = 1080,
	[string]$LogFile = "",
	[Parameter(ValueFromRemainingArguments = $true)]
	[string[]]$GodotArgs = @()
)

$ErrorActionPreference = 'Stop'

$csharpCode = @"
using System;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using Microsoft.Win32.SafeHandles;

public static class SilentGodotDesktopHost
{
    private const uint DESKTOP_ALL = 0x000F01FF;
    private const uint STARTF_USESTDHANDLES = 0x00000100;
    private const uint STARTF_USESHOWWINDOW = 0x00000001;
    private const ushort SW_HIDE = 0;
    private const uint CREATE_NO_WINDOW = 0x08000000;
    private const uint HANDLE_FLAG_INHERIT = 0x00000001;
    private const uint INFINITE = 0xFFFFFFFF;

    [StructLayout(LayoutKind.Sequential)]
    private struct SECURITY_ATTRIBUTES
    {
        public int nLength;
        public IntPtr lpSecurityDescriptor;
        public bool bInheritHandle;
    }

    [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
    private struct STARTUPINFO
    {
        public int cb;
        public string lpReserved;
        public string lpDesktop;
        public string lpTitle;
        public int dwX;
        public int dwY;
        public int dwXSize;
        public int dwYSize;
        public int dwXCountChars;
        public int dwYCountChars;
        public int dwFillAttribute;
        public uint dwFlags;
        public ushort wShowWindow;
        public ushort cbReserved2;
        public IntPtr lpReserved2;
        public IntPtr hStdInput;
        public IntPtr hStdOutput;
        public IntPtr hStdError;
    }

    [StructLayout(LayoutKind.Sequential)]
    private struct PROCESS_INFORMATION
    {
        public IntPtr hProcess;
        public IntPtr hThread;
        public uint dwProcessId;
        public uint dwThreadId;
    }

    [DllImport("user32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern IntPtr CreateDesktop(
        string lpszDesktop, IntPtr lpszDevice, IntPtr pDevmode,
        uint dwFlags, uint dwDesiredAccess, IntPtr lpsa);

    [DllImport("user32.dll", SetLastError = true)]
    private static extern bool CloseDesktop(IntPtr hDesktop);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool CreatePipe(
        out IntPtr hReadPipe, out IntPtr hWritePipe,
        ref SECURITY_ATTRIBUTES lpPipeAttributes, uint nSize);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool SetHandleInformation(IntPtr hObject, uint dwMask, uint dwFlags);

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    private static extern bool CreateProcess(
        string lpApplicationName, string lpCommandLine,
        IntPtr lpProcessAttributes, IntPtr lpThreadAttributes,
        bool bInheritHandles, uint dwCreationFlags,
        IntPtr lpEnvironment, string lpCurrentDirectory,
        ref STARTUPINFO lpStartupInfo, out PROCESS_INFORMATION lpProcessInformation);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern uint WaitForSingleObject(IntPtr hHandle, uint dwMilliseconds);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool GetExitCodeProcess(IntPtr hProcess, out uint lpExitCode);

    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern bool CloseHandle(IntPtr hObject);

    public static int Run(string godotExe, string arguments, string logFile)
    {
        string deskName = "RcrSilentDesk_" + Guid.NewGuid().ToString("N").Substring(0, 8);
        IntPtr hDesk = CreateDesktop(deskName, IntPtr.Zero, IntPtr.Zero, 0, DESKTOP_ALL, IntPtr.Zero);
        if (hDesk == IntPtr.Zero)
        {
            throw new InvalidOperationException("CreateDesktopW failed (Win32 error " + Marshal.GetLastWin32Error() + ").");
        }

        var sa = new SECURITY_ATTRIBUTES
        {
            nLength = Marshal.SizeOf(typeof(SECURITY_ATTRIBUTES)),
            lpSecurityDescriptor = IntPtr.Zero,
            bInheritHandle = true
        };

        IntPtr hOutR = IntPtr.Zero;
        IntPtr hOutW = IntPtr.Zero;
        if (!CreatePipe(out hOutR, out hOutW, ref sa, 0))
        {
            CloseDesktop(hDesk);
            throw new InvalidOperationException("CreatePipe failed (Win32 error " + Marshal.GetLastWin32Error() + ").");
        }
        SetHandleInformation(hOutR, HANDLE_FLAG_INHERIT, 0);

        StreamWriter logWriter = null;
        string prevSilent = Environment.GetEnvironmentVariable("RCR_SILENT_RUN");
        var pi = new PROCESS_INFORMATION();

        try
        {
            if (!string.IsNullOrEmpty(logFile))
            {
                string dir = Path.GetDirectoryName(logFile);
                if (!string.IsNullOrEmpty(dir)) Directory.CreateDirectory(dir);
                logWriter = new StreamWriter(logFile, false, new UTF8Encoding(false)) { AutoFlush = true };
            }

            Environment.SetEnvironmentVariable("RCR_SILENT_RUN", "1");

            var si = new STARTUPINFO
            {
                cb = Marshal.SizeOf(typeof(STARTUPINFO)),
                lpDesktop = deskName,
                dwFlags = STARTF_USESTDHANDLES | STARTF_USESHOWWINDOW,
                wShowWindow = SW_HIDE,
                hStdInput = IntPtr.Zero,
                hStdOutput = hOutW,
                hStdError = hOutW
            };

            string cmdLine = "\"" + godotExe + "\" " + arguments;
            bool ok = CreateProcess(
                null, cmdLine,
                IntPtr.Zero, IntPtr.Zero,
                true, CREATE_NO_WINDOW,
                IntPtr.Zero, null,
                ref si, out pi);

            CloseHandle(hOutW);
            hOutW = IntPtr.Zero;

            if (!ok)
            {
                throw new InvalidOperationException("CreateProcessW failed (Win32 error " + Marshal.GetLastWin32Error() + ").");
            }

            using (var pipeStream = new FileStream(new SafeFileHandle(hOutR, false), FileAccess.Read))
            using (var reader = new StreamReader(pipeStream, Encoding.UTF8))
            {
                string line;
                while ((line = reader.ReadLine()) != null)
                {
                    if (logWriter != null) logWriter.WriteLine(line);
                    else Console.WriteLine(line);
                }
            }

            WaitForSingleObject(pi.hProcess, INFINITE);
            uint ec = 1;
            GetExitCodeProcess(pi.hProcess, out ec);
            return (int)ec;
        }
        finally
        {
            Environment.SetEnvironmentVariable("RCR_SILENT_RUN", prevSilent);
            if (logWriter != null) logWriter.Dispose();
            if (hOutW != IntPtr.Zero) CloseHandle(hOutW);
            if (hOutR != IntPtr.Zero) CloseHandle(hOutR);
            if (pi.hThread != IntPtr.Zero) CloseHandle(pi.hThread);
            if (pi.hProcess != IntPtr.Zero) CloseHandle(pi.hProcess);
            CloseDesktop(hDesk);
        }
    }
}
"@

if (-not ("SilentGodotDesktopHost" -as [type])) {
	Add-Type -TypeDefinition $csharpCode -Language CSharp
}

function Quote-Arg([string]$a) {
	if ($a -match '[\s"]') {
		return '"' + ($a -replace '"', '\"') + '"'
	}
	return $a
}

$argParts = @(
	"--audio-driver", "Dummy",
	"--single-window",
	"--resolution", ("{0}x{1}" -f $Width, $Height),
	"--path", (Quote-Arg $ProjectPath)
)
foreach ($a in $GodotArgs) {
	$argParts += (Quote-Arg $a)
}
$argLine = $argParts -join ' '

$ec = [SilentGodotDesktopHost]::Run($GodotExe, $argLine, $LogFile)
exit $ec
