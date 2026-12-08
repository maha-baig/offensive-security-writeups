<#
.SYNOPSIS
    Build report.pdf from report.md in a report folder, using pandoc and the Eisvogel template.

.EXAMPLE
    .\scripts\build-report.ps1 reports\2027-02-lab-pentest

.NOTES
    Needs pandoc 3.x, a LaTeX engine (MiKTeX installs missing packages on first run),
    and eisvogel.latex in %APPDATA%\pandoc\templates\. See scripts/README.md.
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$ReportDir
)

$ErrorActionPreference = 'Stop'
$dir = Resolve-Path $ReportDir
$source = Join-Path $dir 'report.md'
$output = Join-Path $dir 'report.pdf'

if (-not (Test-Path $source)) { throw "No report.md in $dir" }
if (-not (Get-Command pandoc -ErrorAction SilentlyContinue)) { throw 'pandoc is not installed or not on PATH.' }

$template = Join-Path $env:APPDATA 'pandoc\templates\eisvogel.latex'
if (-not (Test-Path $template)) { throw "Eisvogel template not found at $template" }

# Refuse to build a PDF that would publish a secret.
& python (Join-Path $PSScriptRoot 'check_secrets.py') $source
if ($LASTEXITCODE -ne 0) { throw 'Secret scan failed; fix the report before building the PDF.' }

& pandoc $source `
    --from markdown `
    --template eisvogel `
    --resource-path $dir `
    --pdf-engine xelatex `
    --output $output
if ($LASTEXITCODE -ne 0) { throw "pandoc failed with exit code $LASTEXITCODE" }

Write-Host "Built $output"
