# Trae al PC el ultimo respaldo de cada base (quantfut, tenis, nba) y los originales de NBA que falten.
# El PC no siempre tiene internet: la tarea lo lanza cada 2 h, sale enseguida si ya hubo copia buena hace menos de
# 20 h y reanuda lo que quedo a medias. No borra respaldos antiguos.
#   powershell -File scripts\respaldo_vps.ps1 [-Destino C:\ruta] [-Forzar]
param([string]$Destino = "$HOME\Documents", [switch]$Forzar)
$ErrorActionPreference = "Stop"
$Ssh = "ssh -o BatchMode=yes -o ConnectTimeout=20 -o ServerAliveInterval=15 -o ServerAliveCountMax=4 quantfut"
$Control = Join-Path $Destino "respaldos_quantfut"
New-Item -ItemType Directory -Force $Control | Out-Null
$Ok = Join-Path $Control "ultimo_ok.txt"
$Registro = Join-Path $Control "respaldo.log"

function Anotar([string]$texto) {
    $linea = "{0:yyyy-MM-dd HH:mm:ss} {1}" -f (Get-Date), $texto
    Write-Host $linea
    Add-Content -Path $Registro -Value $linea -Encoding UTF8
}

# cmd y no PowerShell para las redirecciones: PowerShell 5.1 estropea los datos binarios.
function Remoto([string]$orden, [string]$redireccion = "") {
    $salida = & cmd.exe /d /c "$Ssh `"$orden`" $redireccion"
    if ($LASTEXITCODE -ne 0) { throw "ssh devolvio $LASTEXITCODE" }
    return $salida
}

function Copiar-UltimoVolcado([string]$nombre, [string]$patron, [string]$carpeta) {
    New-Item -ItemType Directory -Force $carpeta | Out-Null
    $ruta = Remoto "ls -1t $patron | head -n 1"
    $archivo = ($ruta -split "/")[-1]
    $final = Join-Path $carpeta $archivo
    $bytes, $hash = (Remoto "stat -c %s $ruta && sha256sum $ruta | cut -c1-64")
    $bytes = [int64]$bytes
    if ((Test-Path $final) -and (Get-Item $final).Length -eq $bytes) { Anotar "$nombre al dia: $archivo"; return }
    $parte = "$final.part"
    $tengo = 0
    if (Test-Path $parte) { $tengo = (Get-Item $parte).Length }
    if ($tengo -gt $bytes) { Remove-Item -Force $parte; $tengo = 0 }
    if ($tengo -lt $bytes) {
        Anotar "$nombre descargando $archivo ($([math]::Round($bytes / 1MB)) MB, ya tenia $([math]::Round($tengo / 1MB)))"
        Remoto "tail -c +$($tengo + 1) $ruta" ">> `"$parte`"" | Out-Null
    }
    if ((Get-FileHash -Algorithm SHA256 $parte).Hash -ne $hash) {
        Remove-Item -Force $parte
        throw "$archivo no coincide con el del servidor; se bajara de nuevo"
    }
    Move-Item -Force $parte $final
    Anotar "$nombre listo: $archivo (SHA-256 correcto)"
}

function Copiar-Originales([string]$remoto, [string]$carpeta) {
    New-Item -ItemType Directory -Force $carpeta | Out-Null
    $raiz = (Get-Item $carpeta).FullName.TrimEnd("\") + "\"
    $local = @{}
    Get-ChildItem $carpeta -Recurse -File | ForEach-Object { $local[$_.FullName.Substring($raiz.Length).Replace("\", "/")] = $_ }
    $faltan = New-Object System.Collections.Generic.List[string]
    foreach ($linea in (Remoto "cd $remoto && find . -type f -printf '%s %T@ %P\n'")) {
        $tam, $fecha, $rel = $linea -split " ", 3
        $f = $local[$rel]
        $modificado = [DateTimeOffset]::FromUnixTimeSeconds([int64]($fecha -split "\.")[0]).UtcDateTime
        if (-not $f -or $f.Length -ne [int64]$tam -or $f.LastWriteTimeUtc -lt $modificado.AddSeconds(-2)) { $faltan.Add($rel) }
    }
    $lista = Join-Path $Control "originales.lista"; $tar = Join-Path $Control "originales.tar"
    for ($i = 0; $i -lt $faltan.Count; $i += 1000) {
        $lote = $faltan.GetRange($i, [math]::Min(1000, $faltan.Count - $i))
        [IO.File]::WriteAllText($lista, ($lote -join "`n") + "`n")
        # tar devuelve 1 si un archivo cambia mientras lo lee: vale, la proxima pasada lo vuelve a traer.
        Remoto "cd $remoto && tar -cf - --ignore-failed-read -T - ; [ `$? -le 1 ]" "< `"$lista`" > `"$tar`"" | Out-Null
        & "$env:SystemRoot\System32\tar.exe" -xf $tar -C $carpeta
        if ($LASTEXITCODE -ne 0) { throw "tar devolvio $LASTEXITCODE" }
    }
    Remove-Item -Force $lista, $tar -ErrorAction SilentlyContinue
    Anotar "originales de NBA: $($faltan.Count) archivos nuevos"
}

if (-not $Forzar -and (Test-Path $Ok) -and (Get-Item $Ok).LastWriteTime -gt (Get-Date).AddHours(-20)) { exit 0 }
$fallos = 0
$pasos = @(
    { Copiar-UltimoVolcado "quantfut" "/var/backups/quantfut/qf-*.dump" (Join-Path $Destino "respaldos_quantfut\quantfut") },
    { Copiar-UltimoVolcado "tenis" "/home/qf/backups/tenis-db/tenis-*.dump" (Join-Path $Destino "respaldos_quantfut\tenis-db") },
    { Copiar-UltimoVolcado "nba" "/home/qf/nba-isolated/nba-captura/respaldos/nba_datos_*.dump" (Join-Path $Destino "respaldos_nba\respaldos") },
    { Copiar-Originales "/home/qf/nba-isolated/nba-captura/datos" (Join-Path $Destino "respaldos_nba\datos") })
foreach ($paso in $pasos) {
    try { & $paso } catch { $fallos++; Anotar "FALLO: $($_.Exception.Message)" }
}
if ($fallos) { exit 1 }
Set-Content -Path $Ok -Value (Get-Date -Format "yyyy-MM-dd HH:mm:ss") -Encoding UTF8
Anotar "copia completa"
