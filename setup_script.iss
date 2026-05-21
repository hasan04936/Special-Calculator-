[Setup]
; --- Application Details ---
AppName=Premium Calculator
AppVersion=1.0
AppPublisher=KK GROUP PRIVET LIMITED.
DefaultDirName={autopf}\Premium Calculator
DisableProgramGroupPage=yes

; --- Installer Output Details ---
; This will place the final 'PremiumCalculator_Setup.exe' right in your project folder
OutputDir=.\
OutputBaseFilename=PremiumCalculator_Setup
SetupIconFile=assets\icons\app_icon.ico
Compression=lzma
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
; Grabs the entire PyInstaller distribution folder recursively
Source: "dist\PremiumCalculator\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
; Creates the Start Menu shortcut (Grabs icon directly from the .exe)
Name: "{autoprograms}\Premium Calculator"; Filename: "{app}\PremiumCalculator.exe"

; Creates the Desktop shortcut (Grabs icon directly from the .exe)
Name: "{autodesktop}\Premium Calculator"; Filename: "{app}\PremiumCalculator.exe"; Tasks: desktopicon

[Run]
; Gives the user a checkbox to launch the app immediately after installation
Filename: "{app}\PremiumCalculator.exe"; Description: "{cm:LaunchProgram,Premium Calculator}"; Flags: nowait postinstall skipifsilent

[Registry]
Root: HKCU; Subkey: "Software\PremiumCalculator"; ValueType: string; ValueName: "Installed"; ValueData: "1"; Flags: uninsdeletekey