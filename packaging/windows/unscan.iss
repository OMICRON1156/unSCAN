; Inno Setup 6 script for unSCAN (Non-admin per-user Chinese installer)

#ifndef AppVersion
  #define AppVersion "v0.2.1"
#endif

#ifndef AppNumericVersion
  #define AppNumericVersion "0.2.1.0"
#endif

[Setup]
AppId={{8F6C8D3B-4E12-4A9E-9A55-7B1D9F4A2026}
AppName=unSCAN
AppVersion={#AppVersion}
AppVerName=unSCAN {#AppVersion}
AppPublisher=OMICRON1156
AppPublisherURL=https://github.com/OMICRON1156/unSCAN
AppSupportURL=https://github.com/OMICRON1156/unSCAN/issues
AppUpdatesURL=https://github.com/OMICRON1156/unSCAN/releases
DefaultDirName={autopf}\unSCAN
DefaultGroupName=unSCAN
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\output
OutputBaseFilename=unSCAN-{#AppVersion}-Windows-x64-Setup
SetupIconFile=..\..\assets\app_icon.ico
UninstallDisplayIcon={app}\unSCAN.exe
UninstallDisplayName=unSCAN
VersionInfoVersion={#AppNumericVersion}
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes

[Languages]
Name: "zhcn"; MessagesFile: "compiler:Default.isl"

[Messages]
SetupWindowTitle=安装 %1
WelcomeLabel1=欢迎使用 [name] 安装向导
WelcomeLabel2=即将把 [name/ver] 安装到你的电脑中。%n%n本程序绿色独立运行，无需额外安装 Python 或其他运行环境。
ButtonNext=下一步(&N) >
ButtonBack=< 上一步(&B)
ButtonCancel=取消
ButtonInstall=立即安装(&I)
ButtonFinish=完成(&F)
WizardSelectDir=选择安装位置
SelectDirLabel3=安装向导将把 [name] 安装到以下文件夹中。
SelectDirBrowseLabel=如需更改目录请点击「浏览」，否则直接点击「下一步」。
ButtonBrowse=浏览(&R)...
WizardSelectTasks=选择附加任务
SelectTasksDesc=你希望安装程序执行哪些附加操作？
SelectTasksLabel2=勾选你需要的附加选项，然后点击「下一步」。
WizardReady=准备安装
ReadyLabel1=安装程序现已准备就绪，即将开始安装 [name]。
WizardInstalling=正在安装
InstallingLabel=正在解压并写入文件，请稍候...
FinishedHeadingLabel=[name] 安装完成
FinishedLabelNoIcons=安装程序已成功将 [name] 安装到你的电脑中。
FinishedLabel=安装程序已成功将 [name] 安装到你的电脑中，可通过桌面或开始菜单图标直接启动。
ClickFinish=点击「完成」关闭安装向导。
ExitSetupTitle=退出安装
ExitSetupMessage=安装尚未完成，确定要现在退出吗？

[CustomMessages]
CreateDesktopIcon=创建桌面快捷方式
AdditionalIcons=快捷方式：
LaunchAfterInstall=安装完成后立即启动 unSCAN

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "..\..\dist\unSCAN\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\unSCAN"; Filename: "{app}\unSCAN.exe"
Name: "{autodesktop}\unSCAN"; Filename: "{app}\unSCAN.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\unSCAN.exe"; Description: "{cm:LaunchAfterInstall}"; Flags: nowait postinstall skipifsilent
