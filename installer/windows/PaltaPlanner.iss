#define MyAppName "PaltaPlanner"
#define MyAppVersion "0.3.0"
#define MyAppPublisher "PaltaByte"
#define MyAppExeName "PaltaPlanner.exe"

[Setup]
AppId={{BC441C24-70EF-4DD0-AE96-1717639B7890}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}

DefaultDirName={localappdata}\Programs\PaltaPlanner
DefaultGroupName=PaltaPlanner

OutputDir=..\..\release
OutputBaseFilename=PaltaPlanner-Setup-Windows-x64

SetupIconFile=..\..\assets\paltaplanner.ico
UninstallDisplayIcon={app}\{#MyAppExeName}

Compression=lzma2
SolidCompression=yes
WizardStyle=modern

ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

PrivilegesRequired=lowest

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; \
    Description: "Crear acceso directo en el escritorio"; \
    GroupDescription: "Accesos directos:"

[Files]
Source: "..\..\dist\PaltaPlanner\*"; \
    DestDir: "{app}"; \
    Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\PaltaPlanner"; \
    Filename: "{app}\{#MyAppExeName}"

Name: "{autodesktop}\PaltaPlanner"; \
    Filename: "{app}\{#MyAppExeName}"; \
    Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; \
    Description: "Abrir PaltaPlanner"; \
    Flags: nowait postinstall skipifsilent
