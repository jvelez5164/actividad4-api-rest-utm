#requires -Version 5.1
# Publica archivos con GitHub CLI (gh) SIN ejecutar git.
# Por seguridad, requiere repositorio inicializado en GitHub con --add-readme.
param([string]$RepositoryName = 'actividad4-api-rest-utm')
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path.TrimEnd('\')
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { throw 'GitHub CLI (gh) no esta instalado.' }
$user = (& gh api user --jq '.login').Trim()
if ($LASTEXITCODE -ne 0 -or -not $user) { throw 'No se pudo consultar el usuario de GitHub. Ejecute gh auth status.' }
$repo = "$user/$RepositoryName"
Write-Host "Cuenta autenticada: $user" -ForegroundColor Cyan
Write-Host "Repositorio de destino: $repo" -ForegroundColor Cyan
Write-Host "Carpeta: $root"
$confirm = Read-Host 'Escriba PUBLICAR para subir los archivos al repositorio indicado'
if ($confirm -cne 'PUBLICAR') { Write-Host 'Cancelado: no se modifico GitHub.'; exit 0 }

# Solicita el arbol remoto una sola vez, evitando HTTP 404 por archivos nuevos.
$treeJson = (& gh api "repos/$repo/git/trees/main?recursive=1") -join "`n"
if ($LASTEXITCODE -ne 0) { throw 'No se pudo leer la rama main. Cree el repositorio con --add-readme y revise la cuenta.' }
$tree = $treeJson | ConvertFrom-Json
$known = @{}
foreach ($item in $tree.tree) { if ($item.type -eq 'blob') { $known[$item.path] = $item.sha } }

$files = Get-ChildItem -LiteralPath $root -File -Recurse | Where-Object {
    $relative = $_.FullName.Substring($root.Length + 1).Replace('\','/')
    ($relative -notmatch '(^|/)(\.git|\.venv|venv|__pycache__|\.pytest_cache|node_modules)(/|$)') -and
    ($relative -notmatch '(^|/)\.env($|\.)') -and
    ($relative -notmatch '\.(pyc|pyo|log|pem|key|db|sqlite|sqlite3|zip|png|jpg|jpeg|pdf|docx)$')
} | Sort-Object FullName

foreach ($file in $files) {
    $path = $file.FullName.Substring($root.Length + 1).Replace('\','/')
    # Asegura codificacion correcta de rutas y nombres con espacios.
    $encoded = @(); foreach ($piece in ($path -split '/')) { $encoded += [uri]::EscapeDataString($piece) }
    $endpoint = "repos/$repo/contents/$($encoded -join '/')"
    $payload = @{ message = "Actividad 4: agregar/actualizar $path"; content = [Convert]::ToBase64String([IO.File]::ReadAllBytes($file.FullName)); branch = 'main' }
    if ($known.ContainsKey($path)) { $payload.sha = $known[$path] }
    $tmp = [IO.Path]::GetTempFileName()
    try {
        $json = $payload | ConvertTo-Json -Compress
        [IO.File]::WriteAllText($tmp,$json,(New-Object System.Text.UTF8Encoding($false)))
        & gh api -X PUT $endpoint --input $tmp --silent
        if ($LASTEXITCODE -ne 0) { throw "Falló la subida de $path" }
        Write-Host "OK: $path" -ForegroundColor Green
    } finally { Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue }
}
Write-Host "Publicacion terminada. Abra: https://github.com/$repo" -ForegroundColor Cyan
