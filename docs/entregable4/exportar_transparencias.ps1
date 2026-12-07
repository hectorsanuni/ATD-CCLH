# Abre Transparencias_ConcertFinder.pptx en PowerPoint y lo exporta a PDF.
# Uso: pwsh docs/entregable4/exportar_transparencias.ps1
$pptx = Join-Path $PSScriptRoot "Transparencias_ConcertFinder.pptx"
$pdf  = Join-Path $PSScriptRoot "Transparencias_ConcertFinder.pdf"
$pp = New-Object -ComObject PowerPoint.Application
try {
    $p = $pp.Presentations.Open($pptx, $true, $false, $false)
    $p.SaveAs($pdf, 32)   # 32 = ppSaveAsPDF
    $p.Close()
    Write-Output "PDF generado: $pdf"
} finally {
    $pp.Quit()
}
