# SPDX-License-Identifier: GPL-3.0-or-later
$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = (Resolve-Path -LiteralPath (Join-Path $scriptDir "..")).Path
$distRoot = Join-Path $projectRoot "dist"
$stageRoot = Join-Path $distRoot ("package-" + [Guid]::NewGuid().ToString("N"))
$packageRoot = Join-Path $stageRoot "AirPrice"
$zipPath = Join-Path $scriptDir "airprice-software.zip"
$temporaryZip = Join-Path $stageRoot "airprice-software.zip"

function Assert-UnderRoot {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][string]$Root
    )

    $fullPath = [System.IO.Path]::GetFullPath($Path)
    $fullRoot = [System.IO.Path]::GetFullPath($Root).TrimEnd([char[]]@("\", "/"))
    $rootPrefix = $fullRoot + [System.IO.Path]::DirectorySeparatorChar
    if (-not $fullPath.StartsWith($rootPrefix, [System.StringComparison]::OrdinalIgnoreCase)) {
        throw "Unsafe path outside intended directory: $fullPath"
    }
}

# Only reviewed public files enter the archive. New artifacts require an explicit entry.
$requiredFiles = @(
    ".gitignore",
    "README.md",
    "LICENSE",
    "SECURITY.md",
    "config/config.example.ini",
    "config/requirements.txt",
    "docs/DOCUMENTACAO_TECNICA.md",
    "src/coleta_tcc.py",
    "src/latam_scraper.py",
    "src/scraper_passagens.py",
    "src/scrapers_utils.py",
    "tests/test_price_extraction.py",
    "scripts/build_submission_zip.ps1",
    "scripts/fig4_profile_hour.py",
    "scripts/fig5_route_window.py",
    "scripts/requirements.txt",
    "data/README.md",
    "data/flight_data_may2026.xlsx",
    "data/architecture.pdf",
    "data/use-case-diagram.pdf",
    "data/class-diagram.pdf",
    "data/diagrama_classes.png",
    "data/diagram_sequence.png",
    "data/sequence-diagram-full.pdf",
    "data/sequence_diagram.png",
    "data/home.png",
    "data/manual.png",
    "data/scheduler.png",
    "data/settings.png",
    "validation/README.md",
    "validation/2026-11-18/VALIDATION_PROTOCOL.md",
    "validation/2026-11-18/resultados_por_consulta.csv",
    "validation/2026-11-18/tentativas_validacao.csv",
    "validation/2026-11-18/resumo_numeros.csv",
    "validation/2026-11-18/conferencia_VALID_20261118.xlsx"
)

# Validate the complete list before creating or replacing any package.
foreach ($relativePath in $requiredFiles) {
    $source = Join-Path $projectRoot $relativePath
    Assert-UnderRoot -Path $source -Root $projectRoot
    if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
        throw "Required file not found: $relativePath"
    }
    $item = Get-Item -LiteralPath $source
    if ($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) {
        throw "Linked files are not allowed in the package: $relativePath"
    }
}

New-Item -ItemType Directory -Force -Path $packageRoot | Out-Null
try {
    $manifest = @(
        "AirPrice Software Submission Package",
        "",
        "Reviewed source, tests, documentation, example configuration, and public study materials.",
        "Historical datasets are included unchanged; their notes describe provenance and limitations.",
        "",
        "Excluded: config/config.ini, credentials, DADOS_BRUTOS, LOGS, temporary profiles,",
        "Python caches, virtual environments, local secrets, and pre-existing archives.",
        "",
        "Included files (SHA-256  relative path):"
    )

    foreach ($relativePath in ($requiredFiles | Sort-Object)) {
        $source = Join-Path $projectRoot $relativePath
        $destination = Join-Path $packageRoot $relativePath
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $destination) | Out-Null
        Copy-Item -LiteralPath $source -Destination $destination
        $digest = (Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash.ToLowerInvariant()
        $manifest += "$digest  $relativePath"
    }

    Set-Content -LiteralPath (Join-Path $packageRoot "PACKAGE_CONTENTS.txt") -Value $manifest -Encoding UTF8

    # ZipFile also includes .gitignore on platforms that treat dotfiles as hidden.
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    [System.IO.Compression.ZipFile]::CreateFromDirectory(
        $packageRoot, $temporaryZip, [System.IO.Compression.CompressionLevel]::Optimal, $true
    )
    Assert-UnderRoot -Path $zipPath -Root $scriptDir
    Copy-Item -LiteralPath $temporaryZip -Destination $zipPath -Force
}
finally {
    Assert-UnderRoot -Path $stageRoot -Root $distRoot
    Remove-Item -LiteralPath $stageRoot -Recurse -Force
}

Write-Host "Created: $zipPath"
Write-Host "Files: $($requiredFiles.Count) + PACKAGE_CONTENTS.txt"
Write-Host "SHA-256: $((Get-FileHash -LiteralPath $zipPath -Algorithm SHA256).Hash)"
