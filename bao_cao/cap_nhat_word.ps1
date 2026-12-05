# Cap nhat muc luc / danh sach hinh / bang (truong TOC) va so trang bang MICROSOFT WORD, luu lai va xuat PDF.
# CHAY: powershell -ExecutionPolicy Bypass -File bao_cao\cap_nhat_word.ps1 <duong_dan.docx> [<duong_dan.pdf>]
# Luu y: tren may nay ProgID "Word.Application" co the bi WPS Office chiem (WPS lam mat lien ket noi bo va doi styleId
# thanh so khi luu) -> script tu khoi dong WINWORD.EXE cua Microsoft Office roi gan vao qua ROT, va DUNG neu khong phai
# Microsoft Word. Word da mo san (nguoi dung dang lam viec): khong dong Word, chi mo / dong tai lieu cua script.
param([Parameter(Mandatory = $true)][string]$Docx, [string]$Pdf = "")
$ErrorActionPreference = "Stop"
$Docx = (Resolve-Path $Docx).Path
$exe = @("C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
         "C:\Program Files (x86)\Microsoft Office\root\Office16\WINWORD.EXE") | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $exe) { throw "khong tim thay WINWORD.EXE cua Microsoft Office" }
$daMo = @(Get-Process WINWORD -ErrorAction SilentlyContinue).Count -gt 0
if (-not $daMo) {
    Start-Process -FilePath $exe -ArgumentList "/automation", "/q" -WindowStyle Hidden
}
$word = $null
for ($i = 0; $i -lt 60 -and $word -eq $null; $i++) {
    Start-Sleep -Milliseconds 500
    try { $word = [System.Runtime.InteropServices.Marshal]::GetActiveObject("Word.Application") } catch { $word = $null }
}
if ($word -eq $null) { throw "khong gan duoc vao Microsoft Word" }
if ($word.Path -notmatch "Microsoft Office") { throw "ung dung gan vao khong phai Microsoft Word: $($word.Path)" }
$canhBaoCu = $word.DisplayAlerts
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($Docx, $false, $false, $false, [Type]::Missing, [Type]::Missing, [Type]::Missing,
        [Type]::Missing, [Type]::Missing, [Type]::Missing, [Type]::Missing, $false)
    try {
        if ($doc.ReadOnly) { throw "Word mo tai lieu o che do chi doc: $Docx" }
        for ($vong = 0; $vong -lt 2; $vong++) {          # vong 2: so trang da on dinh sau khi muc luc duoc dien
            foreach ($toc in $doc.TablesOfContents) { $toc.Update() | Out-Null }
            $doc.Fields.Update() | Out-Null
            $doc.Repaginate()
        }
        foreach ($toc in $doc.TablesOfContents) { $toc.Update() | Out-Null }
        $soTrang = $doc.ComputeStatistics(2)
        $doc.Save()
        if ($Pdf -ne "") { $doc.ExportAsFixedFormat($Pdf, 17) }
        Write-Output "Microsoft Word $($word.Version) | so trang: $soTrang ; so muc luc: $($doc.TablesOfContents.Count)"
    }
    finally { $doc.Close($false) }                     # luon dong tai lieu cua script, ke ca khi loi
}
finally {
    try { $word.DisplayAlerts = $canhBaoCu } catch { }
    try {
        if (-not $daMo) {     # Word do script mo: dong tai lieu trang Word tu tao (chua luu, khong noi dung) roi thoat
            foreach ($d in @($word.Documents)) { if ($d.Path -eq "" -and $d.Saved) { $d.Close(0) } }
            if ($word.Documents.Count -eq 0) { $word.Quit() }
        }
    } catch { }
    try { [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null } catch { }
}
