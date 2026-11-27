' cscript //nologo word_pdf.vbs input.docx output.pdf
Option Explicit
Dim args, w, d
Set args = WScript.Arguments
Set w = CreateObject("Word.Application")
w.Visible = False
w.DisplayAlerts = 0
Set d = w.Documents.Open(args(0), False, True)
d.SaveAs2 args(1), 17
WScript.Echo "pdf pages: " & d.ComputeStatistics(2)
d.Close False
w.Quit
