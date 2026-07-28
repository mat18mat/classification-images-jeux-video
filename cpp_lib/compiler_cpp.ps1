# Compilation des binaires C++ (syllabus : modèles en C++ utilisables depuis Python).
# Prérequis : MSYS2 avec paquets mingw-w64-x86_64-gcc et mingw-w64-x86_64-make.
#
# Usage (PowerShell, depuis la racine du projet) :
#   .\cpp_lib\compiler_cpp.ps1
#
# Ou manuellement dans le terminal MSYS2 MinGW64 :
#   cd cpp_lib/build && make ml_runner ml_classif ml_msv ml_pmc ml_rbf

$ErreurActionPreference = "Stop"
$Racine = Split-Path -Parent $PSScriptRoot
$DossierBuild = Join-Path $Racine "cpp_lib\build"

function Trouver-Gpp {
    $candidats = @(
        "C:\msys64\ucrt64\bin\g++.exe",
        "C:\msys64\mingw64\bin\g++.exe",
        "g++",
        "C:\TDM-GCC-64\bin\g++.exe"
    )
    foreach ($chemin in $candidats) {
        if (Get-Command $chemin -ErrorAction SilentlyContinue) {
            return $chemin
        }
    }
    return $null
}

function Trouver-Make {
    $candidats = @(
        "C:\msys64\ucrt64\bin\mingw32-make.exe",
        "C:\msys64\mingw64\bin\mingw32-make.exe",
        "mingw32-make",
        "make",
        "C:\TDM-GCC-64\bin\mingw32-make.exe"
    )
    foreach ($chemin in $candidats) {
        if (Get-Command $chemin -ErrorAction SilentlyContinue) {
            return $chemin
        }
    }
    return $null
}

$gpp = Trouver-Gpp
$make = Trouver-Make

if (-not $gpp -or -not $make) {
    Write-Host "g++ ou make introuvable." -ForegroundColor Yellow
    Write-Host "Installez MSYS2 : https://www.msys2.org/"
    Write-Host "Puis : pacman -S mingw-w64-x86_64-gcc mingw-w64-x86_64-make"
    exit 1
}

Write-Host "Compilateur : $gpp"
Write-Host "Make        : $make"
$binUcrt = Split-Path -Parent $gpp
$env:PATH = "$binUcrt;$env:PATH"
Push-Location $DossierBuild
try {
    $cibles = @(
        "ml_custom",
        "ml_classif", "ml_regression", "ml_msv", "ml_rbf",
        "ml_pmc", "ml_pmc_relu", "ml_pmc_sigm",
        "ml_runner", "ml_core_lib"
    )
    & $make @cibles
    if ($LASTEXITCODE -ne 0) {
        Write-Host "Compilation complète échouée — tentative ml_custom seul…" -ForegroundColor Yellow
        & $make ml_custom ml_core_lib
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
        Write-Host "ml_custom OK. Pour ml_runner : préférez MSYS2 ucrt64 (pacman -S mingw-w64-ucrt-x86_64-gcc make)." -ForegroundColor Yellow
    } else {
        Write-Host "Compilation terminée (binaires + ml_core.dll)." -ForegroundColor Green
    }

    $python = Get-Command python -ErrorAction SilentlyContinue
    if ($python) {
        Write-Host "Compilation module Python ml_core (Cython)…" -ForegroundColor Cyan
        Push-Location (Join-Path $Racine "cpp-python")
        try {
            & $python setup.py build_ext --inplace
            if ($LASTEXITCODE -eq 0) {
                Write-Host "ml_core.pyd prêt dans cpp-python/" -ForegroundColor Green
            } else {
                Write-Host "Cython optionnel : ml_core.dll ctypes reste utilisable." -ForegroundColor Yellow
            }
        } finally {
            Pop-Location
        }
    }
}
finally {
    Pop-Location
}
