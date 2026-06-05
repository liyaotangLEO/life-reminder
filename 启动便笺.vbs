' Life Reminder - Desktop Launcher
' Double-click this file to open the native desktop app

Dim fso, scriptDir, venvPython, appScript

Set fso = CreateObject("Scripting.FileSystemObject")
scriptDir = fso.GetParentFolderName(WScript.ScriptFullName)
venvPython = scriptDir & "\venv\Scripts\pythonw.exe"
appScript  = scriptDir & "\app.py"

' Verify pythonw exists in venv
If Not fso.FileExists(venvPython) Then
  MsgBox "Python not found in venv:" & vbCrLf & venvPython, vbCritical, "Life Reminder"
  WScript.Quit 1
End If

' Verify app.py exists
If Not fso.FileExists(appScript) Then
  MsgBox "App script not found:" & vbCrLf & appScript, vbCritical, "Life Reminder"
  WScript.Quit 1
End If

' Launch silently (0 = hidden window)
Dim shell
Set shell = CreateObject("WScript.Shell")
shell.Run """" & venvPython & """ """ & appScript & """", 0, False

Set shell = Nothing
Set fso   = Nothing
