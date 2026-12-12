; Notebook Library installer, for NSIS 3 (https://nsis.sourceforge.io).
;
; Do not compile this by hand: run build_installer.cmd in the project folder.
; It builds the program and the manuals, reads the version from notebooklibrary\config.py
; and calls
;     makensis /DVERSION=x.y.z installer\NotebookLibrary.nsi
; The installer is written to installer\output\
;
; Who it is for (one page with plain radio buttons and check boxes, easy with a screen reader):
;   Only for me          %LOCALAPPDATA%\Programs\Notebook Library, no administrator needed
;   Everyone on this PC  %ProgramFiles%\Notebook Library, needs an administrator account
; Start menu folder "Notebook Library": the program, the manual in English, Hindi and
; Kannada, and Uninstall. An older copy (the Inno Setup one, an earlier version of this one,
; or a copy installed the other way) is removed first. Notes stay in Documents\NotebookLibrary;
; the uninstaller never deletes them.
;
; Silent install (for administrators and tests):
;   NotebookLibrary-Setup-x.y.z.exe /S [/ALLUSERS | /CURRENTUSER] [/NODESKTOP] [/AUTOSTART] [/D=folder]
; /D= must come last. Silent uninstall:  uninstall.exe /S

Unicode true
SetCompressor /SOLID lzma
ManifestDPIAware true
; Administrators are asked once (UAC) so that "everyone on this PC" can be chosen.
; Standard users are not asked and install only for themselves.
RequestExecutionLevel highest

!ifndef VERSION
  !define VERSION "0.0.0"
!endif
!define APPNAME   "Notebook Library"
!define EXENAME   "NotebookLibrary.exe"
!define PUBLISHER "Notebook Library"
!define UNINSTKEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\NotebookLibrary"
!define RUNKEY    "Software\Microsoft\Windows\CurrentVersion\Run"
!define RUNVALUE  "NotebookLibrary"
; the Inno Setup installer used before 2.1 registered itself under this name
!define INNOKEY   "Software\Microsoft\Windows\CurrentVersion\Uninstall\{8533B7C6-BC1A-4249-9B59-6821B0BCB136}_is1"

!system 'if not exist "output" mkdir "output"'

Name "${APPNAME}"
OutFile "output\NotebookLibrary-Setup-${VERSION}.exe"
BrandingText "${APPNAME} ${VERSION}"
; no InstallDir: .onInit chooses the folder for the way it is installed (or keeps /D=)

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
!include "nsDialogs.nsh"
!include "FileFunc.nsh"

Var AllUsers      ; 1 = everyone on this PC, 0 = only for me
Var IsAdmin       ; 1 when the installer runs with administrator rights
Var WantDesktop       ; 1 = desktop shortcut
Var WantAutoStart     ; 1 = start with Windows
Var DefUser       ; default folders and the folders of copies already installed
Var DefAll
Var PrevUser
Var PrevAll
Var RadioMe
Var RadioAll
Var CheckDesktop
Var CheckStart

!define MUI_ABORTWARNING
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_TEXT "$(RunNow)"
!define MUI_FINISHPAGE_RUN_FUNCTION StartProgram

!insertmacro MUI_PAGE_WELCOME
; GPL-3.0 asks for no agreement, so the page only shows the license with a Next button
!define MUI_LICENSEPAGE_BUTTON "$(^NextBtn)"
!define MUI_LICENSEPAGE_TEXT_BOTTOM " "
!insertmacro MUI_PAGE_LICENSE "..\LICENSE"
Page custom OptionsPage OptionsLeave
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

; The installer screens can be in English or Hindi. NSIS has no Kannada translation.
!insertmacro MUI_LANGUAGE "English"
!insertmacro MUI_LANGUAGE "Hindi"

LangString OptTitle     ${LANG_ENGLISH} "Install options"
LangString OptTitle     ${LANG_HINDI}   "इंस्टॉल के विकल्प"
LangString OptSub       ${LANG_ENGLISH} "Choose who can use Notebook Library and how it starts."
LangString OptSub       ${LANG_HINDI}   "चुनें कि नोटबुक लाइब्रेरी कौन उपयोग करेगा और यह कैसे शुरू होगी।"
LangString ForWhom      ${LANG_ENGLISH} "Install Notebook Library for:"
LangString ForWhom      ${LANG_HINDI}   "नोटबुक लाइब्रेरी किसके लिए इंस्टॉल करें:"
LangString ForMe        ${LANG_ENGLISH} "Only for me (no administrator rights needed)"
LangString ForMe        ${LANG_HINDI}   "केवल मेरे लिए (एडमिनिस्ट्रेटर अधिकार नहीं चाहिए)"
LangString ForAll       ${LANG_ENGLISH} "Everyone who uses this computer"
LangString ForAll       ${LANG_HINDI}   "इस कंप्यूटर के सभी उपयोगकर्ताओं के लिए"
LangString ForAllNoAdm  ${LANG_ENGLISH} "Everyone who uses this computer (needs an administrator account)"
LangString ForAllNoAdm  ${LANG_HINDI}   "इस कंप्यूटर के सभी उपयोगकर्ताओं के लिए (एडमिनिस्ट्रेटर खाता चाहिए)"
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
LangString NeedAdmin    ${LANG_ENGLISH} "Installing or removing Notebook Library for everyone on this computer needs an administrator account."
LangString NeedAdmin    ${LANG_HINDI}   "इस कंप्यूटर के सभी उपयोगकर्ताओं के लिए नोटबुक लाइब्रेरी इंस्टॉल करने या हटाने के लिए एडमिनिस्ट्रेटर खाता चाहिए।"
LangString RemovingOld  ${LANG_ENGLISH} "Removing the older copy of Notebook Library..."
LangString RemovingOld  ${LANG_HINDI}   "नोटबुक लाइब्रेरी की पुरानी प्रति हटाई जा रही है..."
LangString LnkManualEn  ${LANG_ENGLISH} "Manual (English)"
LangString LnkManualEn  ${LANG_HINDI}   "मैनुअल (English)"
LangString LnkManualHi  ${LANG_ENGLISH} "Manual (Hindi)"
LangString LnkManualHi  ${LANG_HINDI}   "मैनुअल (हिन्दी)"
LangString LnkManualKn  ${LANG_ENGLISH} "Manual (Kannada)"
LangString LnkManualKn  ${LANG_HINDI}   "मैनुअल (ಕನ್ನಡ)"
LangString LnkUninstall ${LANG_ENGLISH} "Uninstall Notebook Library"
LangString LnkUninstall ${LANG_HINDI}   "नोटबुक लाइब्रेरी अनइंस्टॉल करें"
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

!macro CHECK_ADMIN
  StrCpy $IsAdmin 0
  UserInfo::GetAccountType
  Pop $0
  ${If} $0 == "Admin"
    StrCpy $IsAdmin 1
  ${EndIf}
!macroend

; The default folder for the way chosen: the folder of a copy already installed that way,
; otherwise the usual one. A folder typed by the person (or /D=) is kept.
Function ChooseFolder
  ${If} $INSTDIR == ""
  ${OrIf} $INSTDIR == $DefUser
  ${OrIf} $INSTDIR == $DefAll
  ${OrIf} $INSTDIR == $PrevUser
  ${OrIf} $INSTDIR == $PrevAll
    ${If} $AllUsers == 1
      StrCpy $INSTDIR $DefAll
      ${If} $PrevAll != ""
        StrCpy $INSTDIR $PrevAll
      ${EndIf}
    ${Else}
      StrCpy $INSTDIR $DefUser
      ${If} $PrevUser != ""
        StrCpy $INSTDIR $PrevUser
      ${EndIf}
    ${EndIf}
  ${EndIf}
FunctionEnd

Function .onInit
  ${IfNot} ${RunningX64}
    MessageBox MB_OK|MB_ICONSTOP "$(Need64)" /SD IDOK
    Abort
  ${EndIf}
  SetRegView 64
  !insertmacro CHECK_ADMIN

  StrCpy $DefUser "$LOCALAPPDATA\Programs\${APPNAME}"
  StrCpy $DefAll  "$PROGRAMFILES64\${APPNAME}"
  ReadRegStr $PrevUser HKCU "${UNINSTKEY}" "InstallLocation"
  ReadRegStr $PrevAll  HKLM "${UNINSTKEY}" "InstallLocation"

  ; the same way as last time; a new install is for the current user only
  StrCpy $AllUsers 0
  ${If} $PrevAll != ""
  ${AndIf} $PrevUser == ""
  ${AndIf} $IsAdmin == 1
    StrCpy $AllUsers 1
  ${EndIf}
  ; the desktop shortcut and starting with Windows as last time (desktop on for a new install)
  StrCpy $WantDesktop 1
  StrCpy $WantAutoStart 0
  ${If} $PrevUser != ""
  ${OrIf} $PrevAll != ""
    StrCpy $WantDesktop 0
    SetShellVarContext current
    ${If} ${FileExists} "$DESKTOP\${APPNAME}.lnk"
      StrCpy $WantDesktop 1
    ${EndIf}
    SetShellVarContext all
    ${If} ${FileExists} "$DESKTOP\${APPNAME}.lnk"
      StrCpy $WantDesktop 1
    ${EndIf}
    SetShellVarContext current
  ${EndIf}
  ${If} $PrevUser != ""
    ReadRegStr $0 HKCU "${RUNKEY}" "${RUNVALUE}"
    ${If} $0 != ""
      StrCpy $WantAutoStart 1
    ${EndIf}
  ${EndIf}
  ${If} $PrevAll != ""
    ReadRegStr $0 HKLM "${RUNKEY}" "${RUNVALUE}"
    ${If} $0 != ""
      StrCpy $WantAutoStart 1
    ${EndIf}
  ${EndIf}

  ${GetParameters} $R0
  ClearErrors
  ${GetOptions} $R0 "/ALLUSERS" $0
  ${IfNot} ${Errors}
    StrCpy $AllUsers 1
  ${EndIf}
  ClearErrors
  ${GetOptions} $R0 "/CURRENTUSER" $0
  ${IfNot} ${Errors}
    StrCpy $AllUsers 0
  ${EndIf}
  ClearErrors
  ${GetOptions} $R0 "/NODESKTOP" $0
  ${IfNot} ${Errors}
    StrCpy $WantDesktop 0
  ${EndIf}
  ClearErrors
  ${GetOptions} $R0 "/AUTOSTART" $0
  ${IfNot} ${Errors}
    StrCpy $WantAutoStart 1
  ${EndIf}

  ${If} $AllUsers == 1
  ${AndIf} $IsAdmin != 1
    MessageBox MB_OK|MB_ICONSTOP "$(NeedAdmin)" /SD IDOK
    SetErrorLevel 740
    Quit
  ${EndIf}
  Call ChooseFolder
  !insertmacro MUI_LANGDLL_DISPLAY
FunctionEnd

; ---------------------------------------------------------------------------
Function OptionsPage
  !insertmacro MUI_HEADER_TEXT "$(OptTitle)" "$(OptSub)"
  nsDialogs::Create 1018
  Pop $0
  ${If} $0 == error
    Abort
  ${EndIf}

  ${NSD_CreateLabel} 0 0 100% 12u "$(ForWhom)"
  Pop $0
  ${NSD_CreateRadioButton} 8u 14u 92% 12u "$(ForMe)"
  Pop $RadioMe
  ${NSD_AddStyle} $RadioMe ${WS_GROUP}
  ${If} $IsAdmin == 1
    ${NSD_CreateRadioButton} 8u 28u 92% 12u "$(ForAll)"
  ${Else}
    ${NSD_CreateRadioButton} 8u 28u 92% 12u "$(ForAllNoAdm)"
  ${EndIf}
  Pop $RadioAll
  ${If} $IsAdmin != 1
    EnableWindow $RadioAll 0
  ${EndIf}
  ${If} $AllUsers == 1
    ${NSD_Check} $RadioAll
  ${Else}
    ${NSD_Check} $RadioMe
  ${EndIf}

  ${NSD_CreateCheckbox} 0 52u 100% 12u "$(SecDesktop)"
  Pop $CheckDesktop
  ${NSD_AddStyle} $CheckDesktop ${WS_GROUP}
  ${If} $WantDesktop == 1
    ${NSD_Check} $CheckDesktop
  ${EndIf}
  ${NSD_CreateCheckbox} 0 66u 100% 12u "$(SecStartup)"
  Pop $CheckStart
  ${If} $WantAutoStart == 1
    ${NSD_Check} $CheckStart
  ${EndIf}

  ; the keyboard starts on the chosen radio button
  ${If} $AllUsers == 1
    ${NSD_SetFocus} $RadioAll
  ${Else}
    ${NSD_SetFocus} $RadioMe
  ${EndIf}
  nsDialogs::Show
FunctionEnd

Function OptionsLeave
  ${NSD_GetState} $RadioAll $0
  ${If} $0 == ${BST_CHECKED}
    StrCpy $AllUsers 1
  ${Else}
    StrCpy $AllUsers 0
  ${EndIf}
  ${NSD_GetState} $CheckDesktop $0
  ${If} $0 == ${BST_CHECKED}
    StrCpy $WantDesktop 1
  ${Else}
    StrCpy $WantDesktop 0
  ${EndIf}
  ${NSD_GetState} $CheckStart $0
  ${If} $0 == ${BST_CHECKED}
    StrCpy $WantAutoStart 1
  ${Else}
    StrCpy $WantAutoStart 0
  ${EndIf}
  Call ChooseFolder
FunctionEnd

; The finish page starts the program through Explorer, so it does not run with the
; administrator rights the installer may have.
Function StartProgram
  Exec '"$WINDIR\explorer.exe" "$INSTDIR\${EXENAME}"'
FunctionEnd

; ---------------------------------------------------------------------------
; Remove a copy installed by the old Inno Setup installer (the notes are not touched).
Function RemoveInnoVersion
  ReadRegStr $0 HKCU "${INNOKEY}" "UninstallString"
  ${If} $0 == ""
    ReadRegStr $0 HKLM "${INNOKEY}" "UninstallString"
  ${EndIf}
  ${If} $0 != ""
    DetailPrint "$(RemovingOld)"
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

; Run the uninstaller of a copy in another folder and wait for it. Input: the folder in $R1.
Function RunOldUninstaller
  ${If} ${FileExists} "$R1\uninstall.exe"
    DetailPrint "$(RemovingOld)"
    ; _?= makes the uninstaller work in place, so ExecWait really waits for it
    ExecWait '"$R1\uninstall.exe" /S _?=$R1'
    Delete "$R1\uninstall.exe"
    RMDir "$R1"
  ${EndIf}
FunctionEnd

; A copy installed the other way (for me / for everyone) or in another folder is removed,
; so Settings, Apps and the Start menu show Notebook Library once.
Function RemoveOtherCopies
  ${If} $PrevUser != ""
    ${If} $AllUsers == 1
    ${OrIf} $PrevUser != $INSTDIR
      ${If} $PrevUser != $INSTDIR
        StrCpy $R1 $PrevUser
        Call RunOldUninstaller
      ${EndIf}
      ; also when the folder is the same, the entries made the other way go
      SetShellVarContext current
      Delete "$SMPROGRAMS\${APPNAME}.lnk"
      Delete "$DESKTOP\${APPNAME}.lnk"
      DeleteRegValue HKCU "${RUNKEY}" "${RUNVALUE}"
      ${If} $AllUsers == 1
        Call DeleteStartMenuFolder
        DeleteRegKey HKCU "${UNINSTKEY}"
      ${EndIf}
    ${EndIf}
  ${EndIf}
  ${If} $PrevAll != ""
  ${AndIf} $IsAdmin == 1
    ${If} $AllUsers == 0
    ${OrIf} $PrevAll != $INSTDIR
      ${If} $PrevAll != $INSTDIR
        StrCpy $R1 $PrevAll
        Call RunOldUninstaller
      ${EndIf}
      ${If} $AllUsers == 0
        SetShellVarContext all
        Call DeleteStartMenuFolder
        Delete "$DESKTOP\${APPNAME}.lnk"
        DeleteRegValue HKLM "${RUNKEY}" "${RUNVALUE}"
        DeleteRegKey HKLM "${UNINSTKEY}"
      ${EndIf}
    ${EndIf}
  ${EndIf}
FunctionEnd

!macro DELETE_START_MENU UN
Function ${UN}DeleteStartMenuFolder
  Delete "$SMPROGRAMS\${APPNAME}\${APPNAME}.lnk"
  Delete "$SMPROGRAMS\${APPNAME}\Manual (English).lnk"
  Delete "$SMPROGRAMS\${APPNAME}\Manual (Hindi).lnk"
  Delete "$SMPROGRAMS\${APPNAME}\Manual (Kannada).lnk"
  Delete "$SMPROGRAMS\${APPNAME}\मैनुअल (English).lnk"
  Delete "$SMPROGRAMS\${APPNAME}\मैनुअल (हिन्दी).lnk"
  Delete "$SMPROGRAMS\${APPNAME}\मैनुअल (ಕನ್ನಡ).lnk"
  Delete "$SMPROGRAMS\${APPNAME}\Uninstall Notebook Library.lnk"
  Delete "$SMPROGRAMS\${APPNAME}\नोटबुक लाइब्रेरी अनइंस्टॉल करें.lnk"
  RMDir "$SMPROGRAMS\${APPNAME}"
FunctionEnd
!macroend
!insertmacro DELETE_START_MENU ""
!insertmacro DELETE_START_MENU "un."

; ---------------------------------------------------------------------------
Section "-Notebook Library" SecMain
  Call WaitForClose
  Call RemoveInnoVersion
  Call RemoveOtherCopies
  ${If} $AllUsers == 1
    SetShellVarContext all
  ${Else}
    SetShellVarContext current
  ${EndIf}
  SetOutPath "$INSTDIR"

  ; files of an older version of this program are removed first, so nothing stale is left
  ${If} ${FileExists} "$INSTDIR\${EXENAME}"
    RMDir /r "$INSTDIR\_internal"
    RMDir /r "$INSTDIR\manuals"
  ${EndIf}
  File /r "..\dist\NotebookLibrary\*.*"
  File "/oname=LICENSE.txt" "..\LICENSE"
  WriteUninstaller "$INSTDIR\uninstall.exe"

  ; Start menu: a folder with the program, the manuals and Uninstall
  ; (versions before 2.5 had a single shortcut in Programs)
  Delete "$SMPROGRAMS\${APPNAME}.lnk"
  Call DeleteStartMenuFolder
  CreateDirectory "$SMPROGRAMS\${APPNAME}"
  CreateShortcut "$SMPROGRAMS\${APPNAME}\${APPNAME}.lnk" "$INSTDIR\${EXENAME}"
  CreateShortcut "$SMPROGRAMS\${APPNAME}\$(LnkManualEn).lnk" "$INSTDIR\manuals\manual-en.html"
  CreateShortcut "$SMPROGRAMS\${APPNAME}\$(LnkManualHi).lnk" "$INSTDIR\manuals\manual-hi.html"
  CreateShortcut "$SMPROGRAMS\${APPNAME}\$(LnkManualKn).lnk" "$INSTDIR\manuals\manual-kn.html"
  CreateShortcut "$SMPROGRAMS\${APPNAME}\$(LnkUninstall).lnk" "$INSTDIR\uninstall.exe"

  ${If} $WantDesktop == 1
    CreateShortcut "$DESKTOP\${APPNAME}.lnk" "$INSTDIR\${EXENAME}"
  ${Else}
    Delete "$DESKTOP\${APPNAME}.lnk"
  ${EndIf}
  ${If} $WantAutoStart == 1
    WriteRegStr SHCTX "${RUNKEY}" "${RUNVALUE}" '"$INSTDIR\${EXENAME}" --minimized'
  ${Else}
    DeleteRegValue SHCTX "${RUNKEY}" "${RUNVALUE}"
  ${EndIf}

  ; SHCTX is HKCU for "only for me" and HKLM for everyone
  WriteRegStr   SHCTX "${UNINSTKEY}" "DisplayName" "${APPNAME}"
  WriteRegStr   SHCTX "${UNINSTKEY}" "DisplayVersion" "${VERSION}"
  WriteRegStr   SHCTX "${UNINSTKEY}" "Publisher" "${PUBLISHER}"
  WriteRegStr   SHCTX "${UNINSTKEY}" "DisplayIcon" "$INSTDIR\${EXENAME}"
  WriteRegStr   SHCTX "${UNINSTKEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr   SHCTX "${UNINSTKEY}" "UninstallString" '"$INSTDIR\uninstall.exe"'
  WriteRegStr   SHCTX "${UNINSTKEY}" "QuietUninstallString" '"$INSTDIR\uninstall.exe" /S'
  WriteRegDWORD SHCTX "${UNINSTKEY}" "NoModify" 1
  WriteRegDWORD SHCTX "${UNINSTKEY}" "NoRepair" 1
  ; the size shown in Settings, Apps
  ${GetSize} "$INSTDIR" "/S=0K" $0 $1 $2
  WriteRegDWORD SHCTX "${UNINSTKEY}" "EstimatedSize" $0
SectionEnd

; ---------------------------------------------------------------------------
Function un.onInit
  !insertmacro MUI_UNGETLANGUAGE
  SetRegView 64
  !insertmacro CHECK_ADMIN
  ; installed for everyone when the HKLM entry points to this folder
  StrCpy $AllUsers 0
  ReadRegStr $0 HKLM "${UNINSTKEY}" "InstallLocation"
  ${If} $0 != ""
  ${AndIf} $0 == $INSTDIR
    StrCpy $AllUsers 1
  ${EndIf}
  ${If} $AllUsers == 1
    ${If} $IsAdmin != 1
      MessageBox MB_OK|MB_ICONSTOP "$(NeedAdmin)" /SD IDOK
      SetErrorLevel 740
      Quit
    ${EndIf}
    SetShellVarContext all
  ${Else}
    SetShellVarContext current
  ${EndIf}
FunctionEnd

Section "Uninstall"
  Call un.WaitForClose
  Call un.DeleteStartMenuFolder
  Delete "$SMPROGRAMS\${APPNAME}.lnk"
  Delete "$DESKTOP\${APPNAME}.lnk"
  DeleteRegValue SHCTX "${RUNKEY}" "${RUNVALUE}"
  DeleteRegKey SHCTX "${UNINSTKEY}"

  ; only the program's own files; never a recursive delete of the whole folder
  RMDir /r "$INSTDIR\_internal"
  RMDir /r "$INSTDIR\manuals"
  Delete "$INSTDIR\${EXENAME}"
  Delete "$INSTDIR\LICENSE.txt"
  Delete "$INSTDIR\uninstall.exe"
  RMDir "$INSTDIR"
  DetailPrint "$(NotesKept)"
SectionEnd
