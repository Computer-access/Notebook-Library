; Notebook Library installer, for NSIS 3 (https://nsis.sourceforge.io).
;
; Do not compile this by hand: run build_installer.cmd in the project folder.
; It builds the program, reads the version from notebooklibrary\config.py and calls
;     makensis /DVERSION=x.y.z installer\NotebookLibrary.nsi
; The installer is written to installer\output\
;
; The program is installed for the current user only, so no administrator rights are
; needed: %LOCALAPPDATA%\Programs\Notebook Library
; Notes stay in Documents\NotebookLibrary. The uninstaller never deletes them.

Unicode true
SetCompressor /SOLID lzma
ManifestDPIAware true
RequestExecutionLevel user

!ifndef VERSION
  !define VERSION "0.0.0"
!endif
!define APPNAME   "Notebook Library"
!define EXENAME   "NotebookLibrary.exe"
!define PUBLISHER "Notebook Library"
!define UNINSTKEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\NotebookLibrary"
!define RUNKEY    "Software\Microsoft\Windows\CurrentVersion\Run"
; the Inno Setup installer used before 2.1 registered itself under this name
!define INNOKEY   "Software\Microsoft\Windows\CurrentVersion\Uninstall\{8533B7C6-BC1A-4249-9B59-6821B0BCB136}_is1"

!system 'if not exist "output" mkdir "output"'

Name "${APPNAME}"
OutFile "output\NotebookLibrary-Setup-${VERSION}.exe"
InstallDir "$LOCALAPPDATA\Programs\${APPNAME}"
InstallDirRegKey HKCU "${UNINSTKEY}" "InstallLocation"
BrandingText "${APPNAME} ${VERSION}"

VIProductVersion "${VERSION}.0"
VIAddVersionKey /LANG=0 "ProductName" "${APPNAME}"
VIAddVersionKey /LANG=0 "ProductVersion" "${VERSION}"
VIAddVersionKey /LANG=0 "FileVersion" "${VERSION}"
VIAddVersionKey /LANG=0 "FileDescription" "${APPNAME} Setup"
VIAddVersionKey /LANG=0 "CompanyName" "${PUBLISHER}"
VIAddVersionKey /LANG=0 "LegalCopyright" "${PUBLISHER}"

!include "MUI2.nsh"
!include "LogicLib.nsh"
!include "x64.nsh"

!define MUI_ABORTWARNING
!define MUI_COMPONENTSPAGE_NODESC
!define MUI_FINISHPAGE_RUN "$INSTDIR\${EXENAME}"
!define MUI_FINISHPAGE_RUN_TEXT "$(RunNow)"

!insertmacro MUI_PAGE_WELCOME
; GPL-3.0 asks for no agreement, so the page only shows the license with a Next button
!define MUI_LICENSEPAGE_BUTTON "$(^NextBtn)"
!define MUI_LICENSEPAGE_TEXT_BOTTOM " "
!insertmacro MUI_PAGE_LICENSE "..\LICENSE"
!insertmacro MUI_PAGE_COMPONENTS
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

; The installer screens can be in English or Hindi. NSIS has no Kannada translation.
!insertmacro MUI_LANGUAGE "English"
!insertmacro MUI_LANGUAGE "Hindi"

LangString SecProgram   ${LANG_ENGLISH} "Notebook Library (required)"
LangString SecProgram   ${LANG_HINDI}   "नोटबुक लाइब्रेरी (ज़रूरी)"
LangString SecDesktop   ${LANG_ENGLISH} "Desktop shortcut"
LangString SecDesktop   ${LANG_HINDI}   "डेस्कटॉप शॉर्टकट"
LangString SecStartup   ${LANG_ENGLISH} "Start when Windows starts (so Control+Alt+N always works)"
LangString SecStartup   ${LANG_HINDI}   "Windows शुरू होने पर चालू करें (ताकि Control+Alt+N हमेशा काम करे)"
LangString RunNow       ${LANG_ENGLISH} "Start Notebook Library now"
LangString RunNow       ${LANG_HINDI}   "नोटबुक लाइब्रेरी अभी शुरू करें"
LangString CloseApp     ${LANG_ENGLISH} "Notebook Library is running. Save your notes and close it, then press Retry."
LangString CloseApp     ${LANG_HINDI}   "नोटबुक लाइब्रेरी चल रही है। अपने नोट सहेजकर उसे बंद करें, फिर Retry दबाएँ।"
LangString Need64       ${LANG_ENGLISH} "Notebook Library needs 64-bit Windows."
LangString Need64       ${LANG_HINDI}   "नोटबुक लाइब्रेरी के लिए 64-बिट Windows चाहिए।"
LangString NotesKept    ${LANG_ENGLISH} "Your notes in Documents\NotebookLibrary were not removed."
LangString NotesKept    ${LANG_HINDI}   "Documents\NotebookLibrary में आपके नोट नहीं हटाए गए।"

; ---------------------------------------------------------------------------
; Ask the person to close the program if it is running (its main window title is the app name).
!macro WAIT_FOR_CLOSE UN
Function ${UN}WaitForClose
  retry:
    System::Call 'user32::FindWindowW(p 0, w "${APPNAME}") p .r0'
    ${If} $0 P<> 0
      MessageBox MB_RETRYCANCEL|MB_ICONEXCLAMATION "$(CloseApp)" /SD IDCANCEL IDRETRY retry
      Abort
    ${EndIf}
FunctionEnd
!macroend
!insertmacro WAIT_FOR_CLOSE ""
!insertmacro WAIT_FOR_CLOSE "un."

Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_OK|MB_ICONSTOP "$(Need64)" /SD IDOK
    Abort
  ${EndIf}
  !insertmacro MUI_LANGDLL_DISPLAY
FunctionEnd

Function un.onInit
  !insertmacro MUI_UNGETLANGUAGE
FunctionEnd

; Remove a copy installed by the old Inno Setup installer (the notes are not touched).
Function RemoveInnoVersion
  ReadRegStr $0 HKCU "${INNOKEY}" "UninstallString"
  ${If} $0 == ""
    ReadRegStr $0 HKLM "${INNOKEY}" "UninstallString"
  ${EndIf}
  ${If} $0 != ""
    DetailPrint "Removing the older version..."
    ExecWait '$0 /VERYSILENT /SUPPRESSMSGBOXES /NORESTART'
    ; Inno's uninstaller finishes its work in a second process: wait (at most 20 seconds)
    ; until it is done, so it cannot delete the files this installer is about to copy
    StrCpy $1 0
    ${Do}
      ReadRegStr $0 HKCU "${INNOKEY}" "UninstallString"
      ReadRegStr $2 HKLM "${INNOKEY}" "UninstallString"
      ${If} $0 == ""
      ${AndIf} $2 == ""
        ${Break}
      ${EndIf}
      Sleep 500
      IntOp $1 $1 + 1
    ${LoopUntil} $1 >= 40
    Sleep 1000
  ${EndIf}
FunctionEnd

; ---------------------------------------------------------------------------
Section "$(SecProgram)" SecMain
  SectionIn RO
  Call WaitForClose
  Call RemoveInnoVersion
  SetShellVarContext current
  SetOutPath "$INSTDIR"

  ; files of an older version of this program are removed first, so nothing stale is left
  ${If} ${FileExists} "$INSTDIR\${EXENAME}"
    RMDir /r "$INSTDIR\_internal"
  ${EndIf}
  File /r "..\dist\NotebookLibrary\*.*"
  File "/oname=LICENSE.txt" "..\LICENSE"

  WriteUninstaller "$INSTDIR\uninstall.exe"
  CreateShortcut "$SMPROGRAMS\${APPNAME}.lnk" "$INSTDIR\${EXENAME}"

  WriteRegStr   HKCU "${UNINSTKEY}" "DisplayName" "${APPNAME}"
  WriteRegStr   HKCU "${UNINSTKEY}" "DisplayVersion" "${VERSION}"
  WriteRegStr   HKCU "${UNINSTKEY}" "Publisher" "${PUBLISHER}"
  WriteRegStr   HKCU "${UNINSTKEY}" "DisplayIcon" "$INSTDIR\${EXENAME}"
  WriteRegStr   HKCU "${UNINSTKEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr   HKCU "${UNINSTKEY}" "UninstallString" '"$INSTDIR\uninstall.exe"'
  WriteRegStr   HKCU "${UNINSTKEY}" "QuietUninstallString" '"$INSTDIR\uninstall.exe" /S'
  WriteRegDWORD HKCU "${UNINSTKEY}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINSTKEY}" "NoRepair" 1
SectionEnd

Section "$(SecDesktop)" SecDesktop
  SetShellVarContext current
  CreateShortcut "$DESKTOP\${APPNAME}.lnk" "$INSTDIR\${EXENAME}"
SectionEnd

Section /o "$(SecStartup)" SecStartup
  WriteRegStr HKCU "${RUNKEY}" "NotebookLibrary" '"$INSTDIR\${EXENAME}" --minimized'
SectionEnd

Section "-size"
  ; the size shown in Settings, Apps
  SectionGetSize ${SecMain} $0
  WriteRegDWORD HKCU "${UNINSTKEY}" "EstimatedSize" $0
SectionEnd

; ---------------------------------------------------------------------------
Section "Uninstall"
  Call un.WaitForClose
  SetShellVarContext current
  Delete "$SMPROGRAMS\${APPNAME}.lnk"
  Delete "$DESKTOP\${APPNAME}.lnk"
  DeleteRegValue HKCU "${RUNKEY}" "NotebookLibrary"
  DeleteRegKey HKCU "${UNINSTKEY}"

  ; only the program's own files; never a recursive delete of the whole folder
  RMDir /r "$INSTDIR\_internal"
  Delete "$INSTDIR\${EXENAME}"
  Delete "$INSTDIR\LICENSE.txt"
  Delete "$INSTDIR\uninstall.exe"
  RMDir "$INSTDIR"
  DetailPrint "$(NotesKept)"
SectionEnd
