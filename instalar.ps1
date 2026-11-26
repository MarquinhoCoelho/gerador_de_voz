# Instala a skill "gerador-de-voz" no Claude Code deste computador.
# Uso (PowerShell, dentro da pasta do repositório):  .\instalar.ps1
$ErrorActionPreference = 'Stop'
$origem  = Join-Path $PSScriptRoot 'skills\gerador-de-voz'
$destino = Join-Path $env:USERPROFILE '.claude\skills\gerador-de-voz'

if (-not (Test-Path $origem)) { throw "Pasta da skill nao encontrada: $origem" }
New-Item -ItemType Directory -Force (Split-Path $destino) | Out-Null
if (Test-Path $destino) { Remove-Item -Recurse -Force $destino }
Copy-Item -Recurse $origem $destino

$pasta = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'minha-voz'
New-Item -ItemType Directory -Force $pasta | Out-Null
Copy-Item (Join-Path $origem 'ROTEIRO-GRAVACAO.md') $pasta -Force

Write-Host ""
Write-Host "Pronto! Skill instalada em: $destino"
Write-Host "Pasta para a sua gravacao: $pasta"
Write-Host "Agora abra o Claude Code e escreva: quero clonar minha voz"
