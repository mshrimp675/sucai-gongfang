; Inno Setup script for 素材工坊. Built by packaging\build.ps1.
#define AppVer GetEnv("SUCAI_VERSION")
#if AppVer == ""
  #define AppVer "1.0.0"
#endif

[Setup]
AppId={{6B7C1E52-3F0A-4D7E-9C2B-5A1D8E4F7C30}
AppName=素材工坊
AppVersion={#AppVer}
AppVerName=素材工坊 {#AppVer}
AppPublisher=Sucai Gongfang
DefaultDirName={autopf}\SucaiGongfang
DefaultGroupName=素材工坊
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=..\dist
OutputBaseFilename=SucaiGongfang-Setup-{#AppVer}
SetupIconFile=..\icon.ico
UninstallDisplayIcon={app}\SucaiGongfang.exe
UninstallDisplayName=素材工坊
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
LicenseFile=..\LICENSE

[Messages]
SetupAppTitle=安装
SetupWindowTitle=安装 - %1
WelcomeLabel1=欢迎安装 [name]
WelcomeLabel2=接下来会把 [name/ver] 安装到你的电脑。%n%n建议先关闭其他程序再继续。
ButtonNext=下一步(&N) >
ButtonBack=< 上一步(&B)
ButtonCancel=取消
ButtonInstall=安装(&I)
ButtonFinish=完成(&F)
ButtonBrowse=浏览(&R)...
ButtonYes=是(&Y)
ButtonNo=否(&N)
ExitSetupTitle=退出安装
ExitSetupMessage=安装还没完成。现在退出的话，程序不会被安装。%n%n确定要退出吗？
WizardLicense=授权协议
LicenseLabel=继续之前请看一下下面的授权协议。
LicenseLabel3=素材工坊是开源软件（GPL-3.0）。请接受协议后继续。
LicenseAccepted=我接受(&A)
LicenseNotAccepted=我不接受(&D)
WizardSelectDir=选择安装位置
SelectDirDesc=[name] 要装在哪里？
SelectDirLabel3=安装程序会把 [name] 装到下面的文件夹。
SelectDirBrowseLabel=按「下一步」继续。要换位置的话按「浏览」。
WizardSelectTasks=附加选项
SelectTasksDesc=还要做哪些事？
SelectTasksLabel2=选好之后按「下一步」。
WizardReady=准备好了
ReadyLabel1=现在可以开始安装 [name]。
ReadyLabel2a=按「安装」开始。
WizardInstalling=正在安装
InstallingLabel=正在把 [name] 装到你的电脑，请稍等…
FinishedHeadingLabel=[name] 安装完成
FinishedLabelNoIcons=[name] 已经装好了。
FinishedLabel=[name] 已经装好了，可以从桌面或开始菜单打开。
ClickFinish=按「完成」结束安装。
StatusExtractFiles=正在解压文件…
StatusCreateIcons=正在建立快捷方式…
StatusUninstalling=正在卸载 %1…
UninstallStatusLabel=正在从你的电脑移除 %1，请稍等。
ConfirmUninstall=确定要完全移除 %1 吗？
UninstalledAll=%1 已经从你的电脑移除。
DiskSpaceMBLabel=需要至少 [mb] MB 硬盘空间。
PrivilegesRequiredOverrideTitle=选择安装方式
PrivilegesRequiredOverrideInstruction=要给谁安装？
PrivilegesRequiredOverrideText1=可以给电脑上所有用户安装（需要管理员权限），或只给你自己安装。
PrivilegesRequiredOverrideText2=可以只给你自己安装，或给所有用户安装（需要管理员权限）。
PrivilegesRequiredOverrideAllUsers=给所有用户安装(&A)
PrivilegesRequiredOverrideAllUsersRecommended=给所有用户安装（推荐）(&A)
PrivilegesRequiredOverrideCurrentUser=只给我安装(&M)
PrivilegesRequiredOverrideCurrentUserRecommended=只给我安装（推荐）(&M)

[CustomMessages]
RunEntryExec=打开 %1
AdditionalIcons=快捷方式：
CreateDesktopIcon=在桌面放一个图标(&D)

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "..\dist\SucaiGongfang\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\素材工坊"; Filename: "{app}\SucaiGongfang.exe"
Name: "{autodesktop}\素材工坊"; Filename: "{app}\SucaiGongfang.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\SucaiGongfang.exe"; Description: "{cm:RunEntryExec,素材工坊}"; Flags: nowait postinstall skipifsilent
