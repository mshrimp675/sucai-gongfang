; Inno Setup script for Footage Workshop (素材工坊). Built by packaging\build.ps1. English + Simplified Chinese.
#define AppVer GetEnv("SUCAI_VERSION")
#if AppVer == ""
  #define AppVer "1.0.0"
#endif

[Setup]
AppId={{6B7C1E52-3F0A-4D7E-9C2B-5A1D8E4F7C30}
AppName={cm:AppName}
AppVersion={#AppVer}
AppVerName={cm:AppName} {#AppVer}
AppPublisher=COOL COOL BIRD PRODUCTION
AppPublisherURL=https://www.instagram.com/coolcoolbird_production/
WizardImageFile=wizard.bmp
WizardSmallImageFile=wizard-small.bmp
DefaultDirName={autopf}\SucaiGongfang
DefaultGroupName=Footage Workshop
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=..\dist
OutputBaseFilename=SucaiGongfang-Setup-{#AppVer}
SetupIconFile=..\icon.ico
UninstallDisplayIcon={app}\SucaiGongfang.exe
UninstallDisplayName=Footage Workshop 素材工坊
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
LicenseFile=..\LICENSE
ShowLanguageDialog=yes
LanguageDetectionMethod=none

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "zh"; MessagesFile: "compiler:Default.isl"

[LangOptions]
zh.LanguageName=简体中文
zh.LanguageID=$0804

[Messages]
zh.SetupAppTitle=安装
zh.SetupWindowTitle=安装 - %1
zh.WelcomeLabel1=欢迎安装 [name]%n由 COOL COOL BIRD PRODUCTION 出品
en.WelcomeLabel1=Welcome to [name]%nby COOL COOL BIRD PRODUCTION
zh.WelcomeLabel2=接下来会把 [name/ver] 安装到你的电脑。%n%n建议先关闭其他程序再继续。
zh.ButtonNext=下一步(&N) >
zh.ButtonBack=< 上一步(&B)
zh.ButtonCancel=取消
zh.ButtonInstall=安装(&I)
zh.ButtonFinish=完成(&F)
zh.ButtonBrowse=浏览(&R)...
zh.ButtonYes=是(&Y)
zh.ButtonNo=否(&N)
zh.ExitSetupTitle=退出安装
zh.ExitSetupMessage=安装还没完成。现在退出的话，程序不会被安装。%n%n确定要退出吗？
zh.WizardLicense=授权协议
zh.LicenseLabel=继续之前请看一下下面的授权协议。
zh.LicenseLabel3=素材工坊是开源软件（GPL-3.0）。请接受协议后继续。
zh.LicenseAccepted=我接受(&A)
zh.LicenseNotAccepted=我不接受(&D)
zh.WizardSelectDir=选择安装位置
zh.SelectDirDesc=[name] 要装在哪里？
zh.SelectDirLabel3=安装程序会把 [name] 装到下面的文件夹。
zh.SelectDirBrowseLabel=按「下一步」继续。要换位置的话按「浏览」。
zh.WizardSelectTasks=附加选项
zh.SelectTasksDesc=还要做哪些事？
zh.SelectTasksLabel2=选好之后按「下一步」。
zh.WizardReady=准备好了
zh.ReadyLabel1=现在可以开始安装 [name]。
zh.ReadyLabel2a=按「安装」开始。
zh.WizardInstalling=正在安装
zh.InstallingLabel=正在把 [name] 装到你的电脑，请稍等…
zh.FinishedHeadingLabel=[name] 安装完成
zh.FinishedLabelNoIcons=[name] 已经装好了。
zh.FinishedLabel=[name] 已经装好了，可以从桌面或开始菜单打开。
zh.ClickFinish=按「完成」结束安装。
zh.StatusExtractFiles=正在解压文件…
zh.StatusCreateIcons=正在建立快捷方式…
zh.StatusUninstalling=正在卸载 %1…
zh.UninstallStatusLabel=正在从你的电脑移除 %1，请稍等。
zh.ConfirmUninstall=确定要完全移除 %1 吗？
zh.UninstalledAll=%1 已经从你的电脑移除。
zh.DiskSpaceMBLabel=需要至少 [mb] MB 硬盘空间。
zh.PrivilegesRequiredOverrideTitle=选择安装方式
zh.PrivilegesRequiredOverrideInstruction=要给谁安装？
zh.PrivilegesRequiredOverrideText1=可以给电脑上所有用户安装（需要管理员权限），或只给你自己安装。
zh.PrivilegesRequiredOverrideText2=可以只给你自己安装，或给所有用户安装（需要管理员权限）。
zh.PrivilegesRequiredOverrideAllUsers=给所有用户安装(&A)
zh.PrivilegesRequiredOverrideAllUsersRecommended=给所有用户安装（推荐）(&A)
zh.PrivilegesRequiredOverrideCurrentUser=只给我安装(&M)
zh.PrivilegesRequiredOverrideCurrentUserRecommended=只给我安装（推荐）(&M)

[CustomMessages]
en.AppName=Footage Workshop
zh.AppName=素材工坊
en.RunEntryExec=Open %1
zh.RunEntryExec=打开 %1
en.AdditionalIcons=Shortcuts:
en.CreateDesktopIcon=Put an icon on the &desktop
zh.AdditionalIcons=快捷方式：
zh.CreateDesktopIcon=在桌面放一个图标(&D)

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "..\dist\SucaiGongfang\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{cm:AppName}"; Filename: "{app}\SucaiGongfang.exe"
Name: "{autodesktop}\{cm:AppName}"; Filename: "{app}\SucaiGongfang.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\SucaiGongfang.exe"; Description: "{cm:RunEntryExec,{cm:AppName}}"; Flags: nowait postinstall skipifsilent

[InstallDelete]
; 1.x shortcuts were named 素材工坊
Type: files; Name: "{autodesktop}\素材工坊.lnk"
Type: files; Name: "{autoprograms}\素材工坊\素材工坊.lnk"
Type: dirifempty; Name: "{autoprograms}\素材工坊"

[Registry]
; tell the app which language the installer used (first start only)
Root: HKCU; Subkey: "Software\SucaiGongfang"; ValueType: string; ValueName: "lang"; ValueData: "{language}"
