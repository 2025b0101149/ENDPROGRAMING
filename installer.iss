#define AppName "ENDPROGRAMING"
#define AppVersion "1.3.0"
[Setup]
SetupIconFile=assets\icon.ico
AppId={{4F8E0238-45E8-4A47-BDA9-C2308D85BCE2}
AppName={#AppName}
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\ENDPROGRAMING
DefaultGroupName={#AppName}
PrivilegesRequired=lowest
OutputDir=installer-output
OutputBaseFilename=ENDPROGRAMING-Setup
Compression=lzma2
SolidCompression=yes
UninstallDisplayIcon={app}\ENDPROGRAMING.exe
[Files]
Source: "dist\ENDPROGRAMING\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\ENDPROGRAMING"; Filename: "{app}\ENDPROGRAMING.exe"
Name: "{autodesktop}\ENDPROGRAMING"; Filename: "{app}\ENDPROGRAMING.exe"
[Run]
Filename: "{app}\ENDPROGRAMING.exe"; Description: "Launch ENDPROGRAMING"; Flags: nowait postinstall skipifsilent
