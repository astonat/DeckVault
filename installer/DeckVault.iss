[Setup]
AppId={{8F4B9E2A-4D1C-4A8E-9C3B-7F2D1E5A6B90}
AppName=DeckVault
AppVersion=1.5.13
AppPublisher=DeckVault
AppPublisherURL=https://github.com/astonat/DeckVault
AppSupportURL=https://github.com/astonat/DeckVault/releases
DefaultDirName={localappdata}\Programs\DeckVault
DefaultGroupName=DeckVault
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
DisableProgramGroupPage=yes
SetupIconFile=C:\DeckVault\companion\deckvault.ico
UninstallDisplayIcon={app}\DeckVault.exe
OutputDir=C:\DeckVault\installer\out
OutputBaseFilename=DeckVault-Setup-v1.5.13
Compression=lzma2/fast
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"
Name: "contextmenu"; Description: "Add ""Open with DeckVault"" to Windows Explorer right-click menu"; GroupDescription: "Windows Integration:"

[Files]
Source: "C:\DeckVault\build\pyi_dist\DeckVault\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\DeckVault"; Filename: "{app}\DeckVault.exe"
Name: "{autodesktop}\DeckVault"; Filename: "{app}\DeckVault.exe"; Tasks: desktopicon

[Registry]
Root: HKCU; Subkey: "Software\Classes\SystemFileAssociations\video\shell\DeckVault"; ValueType: string; ValueData: "Open with DeckVault"; Tasks: contextmenu; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\SystemFileAssociations\video\shell\DeckVault"; ValueType: string; ValueName: "Icon"; ValueData: """{app}\DeckVault.exe"",0"; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\SystemFileAssociations\video\shell\DeckVault\command"; ValueType: string; ValueData: """{app}\DeckVault.exe"" --player ""%1"""; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\Directory\shell\DeckVault"; ValueType: string; ValueData: "Open in DeckVault"; Tasks: contextmenu; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\Directory\shell\DeckVault"; ValueType: string; ValueName: "Icon"; ValueData: """{app}\DeckVault.exe"",0"; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\Directory\shell\DeckVault\command"; ValueType: string; ValueData: """{app}\DeckVault.exe"" --app"; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\Directory\Background\shell\DeckVault"; ValueType: string; ValueData: "Open in DeckVault"; Tasks: contextmenu; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\Directory\Background\shell\DeckVault"; ValueType: string; ValueName: "Icon"; ValueData: """{app}\DeckVault.exe"",0"; Tasks: contextmenu
Root: HKCU; Subkey: "Software\Classes\Directory\Background\shell\DeckVault\command"; ValueType: string; ValueData: """{app}\DeckVault.exe"" --app"; Tasks: contextmenu

[Run]
Filename: "{app}\DeckVault.exe"; Description: "Launch DeckVault"; Flags: nowait postinstall skipifsilent
