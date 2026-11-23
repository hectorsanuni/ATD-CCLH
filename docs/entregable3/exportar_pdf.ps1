# Abre Entregable3_ATD.docx en Word, actualiza los índices (secciones, tablas, figuras) y lo exporta a PDF.
# Uso: pwsh docs/entregable3/exportar_pdf.ps1
$docx = Join-Path $PSScriptRoot "Entregable3_ATD.docx"
$pdf  = Join-Path $PSScriptRoot "Entregable3_ATD.pdf"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $doc = $word.Documents.Open($docx)
    # Dos pasadas: la primera numera tablas/figuras, la segunda pone bien los números de página de los índices
    1..2 | ForEach-Object {
        $doc.Fields.Update() | Out-Null
        foreach ($t in $doc.TablesOfContents) { $t.Update() | Out-Null }
        foreach ($t in $doc.TablesOfFigures) { $t.Update() | Out-Null }
    }
    $doc.Save()
    $doc.ExportAsFixedFormat($pdf, 17)   # 17 = wdExportFormatPDF
    $doc.Close(0)
    Write-Output "PDF generado: $pdf"
} finally {
    $word.Quit()
}
