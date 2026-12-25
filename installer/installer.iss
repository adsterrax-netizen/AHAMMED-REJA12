[Setup]
AppName=REJA AI
AppVersion=0.2.0
DefaultDirName={localappdata}\Programs\REJA AI
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=REJA_AI_Setup
Compression=lzma
SolidCompression=yes
UninstallDisplayIcon={app}\REJA_AI.exe

[Files]
Source: "..\dist\REJA_AI.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\REJA AI"; Filename: "{app}\REJA_AI.exe"
Name: "{autodesktop}\REJA AI"; Filename: "{app}\REJA_AI.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked
