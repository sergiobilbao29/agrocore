# ============================================================
# AgroCore - actualizador automatico
# Pulla la ultima version del repo, aplica migraciones de DB y reinicia el server.
# Uso:
#   - Doble clic al acceso directo "Actualizar AgroCore" en el menu Inicio
#   - O ejecutar manualmente: powershell -ExecutionPolicy Bypass -File Update-AgroCore.ps1
# Backup automatico ANTES de tocar nada. Si algo falla, el .sql queda en C:\AgroCore\backups.
# ============================================================
param(
  # Si no se pasa, usa la carpeta donde esta ESTE script (asi cada copia actualiza
  # su propia instalacion: C:\AgroCore, C:\AgroCore-Borghi, etc.)
  [string]$InstallDir = "",
  [switch]$SkipBackup = $false,
  # Modo desatendido (lo lanza el sistema mismo desde el boton "Instalar
  # actualizacion ahora" en la web). NO espera Enter al terminar.
  [switch]$Unattended = $false,
  # Puerto de ESTA instancia (Demo/Peiretti 3100, Borghi 3101). Si no se pasa, se
  # lee del .env de la instalacion. Se usa para matar SOLO el node de esta instancia.
  [int]$Puerto = 0,
  # Nombre del servicio Windows de ESTA instancia (vacio = autodetectar por la carpeta).
  # Demo: (vacio). Peiretti: AgroCore-Backend. Borghi: AgroCore-Borghi.
  [string]$Servicio = ""
)
# --- Resolucion automatica de instancia (para que la copia de cada install se actualice a si misma) ---
if (-not $InstallDir) { $InstallDir = if ($PSScriptRoot) { $PSScriptRoot } else { "C:\AgroCore" } }
if (-not $Puerto -or $Puerto -eq 0) {
  $envFile = Join-Path $InstallDir "backend\.env"
  if (Test-Path $envFile) {
    $m = Select-String -Path $envFile -Pattern '^\s*PORT\s*=\s*(\d+)' | Select-Object -First 1
    if ($m) { $Puerto = [int]$m.Matches[0].Groups[1].Value }
  }
  if (-not $Puerto -or $Puerto -eq 0) { $Puerto = 3100 }
}
if (-not $Servicio) {
  # Autodeteccion por el NOMBRE de la carpeta (inequivoco). Como todas las instancias
  # comparten el mismo nssm.exe, no sirve mirar el PathName del servicio.
  #   C:\AgroCore-Bovio  -> AgroCore-Bovio-Backend
  #   C:\AgroCore (Demo) -> AgroCore-Backend  o  AgroCore-Demo-Backend
  try {
    $leaf = Split-Path $InstallDir -Leaf
    $cands = if ($leaf -match '^AgroCore-(.+)$') { @("AgroCore-$($Matches[1])-Backend") } else { @('AgroCore-Backend','AgroCore-Demo-Backend') }
    foreach ($c in $cands) { if (Get-Service -Name $c -ErrorAction SilentlyContinue) { $Servicio = $c; break } }
  } catch {}
}
Write-Host "[..] Instancia: $InstallDir  (puerto $Puerto, servicio $(if($Servicio){$Servicio}else{'-'}))" -ForegroundColor Gray
# Nombre de servicio efectivo: si no vino por parametro ni autodeteccion, probamos el legacy.
$svcName = if ($Servicio) { $Servicio } else { 'AgroCore-Backend' }

function Pause-IfInteractive($prompt) {
  if (-not $Unattended) { Read-Host $prompt | Out-Null }
}

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

# --- Git SIEMPRE no-interactivo -------------------------------------------------
# Si el repo es privado y el update corre como SYSTEM (lo lanza el boton "Instalar"
# via Programador de tareas), git pediria usuario/contrasena y se COLGARIA hasta el
# timeout (de ahi el "error que no dice nada" / timeout de 5 min). Con esto, git
# FALLA RAPIDO en vez de colgarse, y el reset --hard de mas abajo deja un mensaje claro.
$env:GIT_TERMINAL_PROMPT = '0'
$env:GCM_INTERACTIVE     = 'Never'
$env:GIT_ASKPASS         = 'echo'
$env:SSH_ASKPASS         = 'echo'

# --- Log a disco (para poder diagnosticar fallas silenciosas) -------------------
try {
  $logDir = Join-Path $InstallDir 'logs'
  if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir -Force | Out-Null }
  $logFile = Join-Path $logDir ('update-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.log')
  Start-Transcript -Path $logFile -Append -Force | Out-Null
} catch {}

function H1($msg) { Write-Host "`n========================================" -ForegroundColor Cyan; Write-Host " $msg" -ForegroundColor Cyan; Write-Host "========================================" -ForegroundColor Cyan }
function Ok($msg) { Write-Host "[OK] $msg" -ForegroundColor Green }
function Info($msg) { Write-Host "[..] $msg" -ForegroundColor Gray }
function Warn($msg) { Write-Host "[!]  $msg" -ForegroundColor Yellow }
function Err($msg) { Write-Host "[ER] $msg" -ForegroundColor Red }

# Reinicia ESTA instancia. Se llama SIEMPRE al final (aunque algo haya fallado),
# para no dejar nunca el sistema caido. Usa las variables de script $svcInstalado /
# $svcName / $InstallDir que se definen en el paso 5 (ya corrio antes de llamar aca).
function Restart-Instance {
  H1 "Reiniciando AgroCore..."
  if ($script:svcInstalado) {
    Info "Arrancando servicio $script:svcName..."
    try { Start-Service -Name $script:svcName -ErrorAction Stop; Start-Sleep -Seconds 3; Ok "Servicio arrancado." }
    catch { Err "No se pudo arrancar el servicio: $($_.Exception.Message)"; Err "Revisa $InstallDir\logs\backend-err.log" }
  } else {
    $vbs = Join-Path $InstallDir "INICIAR-AGROCORE.vbs"
    if (Test-Path $vbs) {
      Start-Process "wscript.exe" -ArgumentList "`"$vbs`"" -WindowStyle Hidden
      Start-Sleep -Seconds 3; Ok "AgroCore reiniciado (modo legacy via VBS)."
    } else { Warn "No hay servicio ni VBS launcher. Inicia AgroCore manualmente." }
  }
}

# Log de TODO el proceso a un archivo. Clave cuando corre desatendido (lanzado por el
# boton de la web como tarea SYSTEM, sin consola visible): asi queda el motivo real
# de cualquier fallo en logs\update-<fecha>.log.
$script:UpdateLog = $null
try {
  $logDir = Join-Path $InstallDir "logs"
  if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir -Force | Out-Null }
  $script:UpdateLog = Join-Path $logDir ("update-" + (Get-Date -Format "yyyyMMdd-HHmmss") + ".log")
  Start-Transcript -Path $script:UpdateLog -Append -Force | Out-Null
} catch {}

H1 "AgroCore - Actualizador automatico"

# 1. Verificar que existe la instalacion
if (-not (Test-Path $InstallDir)) { Err "No se encuentra AgroCore en $InstallDir"; pause; exit 1 }
$backendDir = Join-Path $InstallDir "backend"
if (-not (Test-Path $backendDir)) { Err "No se encuentra el backend en $backendDir"; pause; exit 1 }
Ok "Instalacion encontrada: $InstallDir"

# 2. Leer AGROCORE_REPO del .env (con fallback al default)
$envFileForRepo = Join-Path $backendDir ".env"
$repoSlug = "sergiobilbao29/agrocore"
if (Test-Path $envFileForRepo) {
  $repoLine = Select-String -Path $envFileForRepo -Pattern '^AGROCORE_REPO=' -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($repoLine) {
    $val = $repoLine.Line -replace '^AGROCORE_REPO=',''
    $val = $val.Trim().Trim('"').Trim("'")
    if ($val) { $repoSlug = $val }
  }
}
Info "Repositorio de actualizaciones: $repoSlug"

# 3. Verificar version actual vs ultima disponible
H1 "Verificando version disponible..."
$currentVersion = "desconocida"
$latestVersion  = "desconocida"
try {
  $r = Invoke-RestMethod -Uri "http://localhost:$Puerto/api/system/version" -TimeoutSec 5
  $currentVersion = $r.version
  Info "Version instalada: $currentVersion"
} catch {
  Warn "No se pudo consultar el sistema corriendo. Esta apagado? Continuamos igual."
}
try {
  $headers = @{ 'Accept' = 'application/vnd.github+json'; 'User-Agent' = 'AgroCore-Updater' }
  $r = Invoke-RestMethod -Uri "https://api.github.com/repos/$repoSlug/releases/latest" -Headers $headers -TimeoutSec 10
  $latestVersion = $r.tag_name -replace '^v',''
  Info "Ultima version publicada: $latestVersion"
} catch {
  Warn "No se pudo consultar GitHub ($repoSlug). Continuamos con git pull."
}

if ($currentVersion -ne "desconocida" -and $latestVersion -ne "desconocida" -and $currentVersion -eq $latestVersion) {
  Ok "Ya estas en la ultima version ($currentVersion). Nada que hacer."
  Pause-IfInteractive "Presiona Enter para salir"
  exit 0
}

# Si no se pudo determinar la ultima version (sin releases publicadas o sin internet),
# preguntar antes de seguir.
if ($latestVersion -eq "desconocida") {
  Warn "No se pudo determinar la ultima version remota."
  Warn "Esto pasa si el repositorio no tiene releases publicadas todavia, o si no hay internet."
  # En modo DESATENDIDO (lo lanza el boton 'Actualizar' del panel, corriendo como SYSTEM
  # sin consola) NO podemos preguntar: un Read-Host se autoresponde vacio = 'No' y la
  # actualizacion quedaba cancelada en silencio (le pasaba a instancias sin AGROCORE_REPO
  # en el .env). En desatendido FORZAMOS el update por git; solo preguntamos si es
  # interactivo (una persona corriendo el script a mano).
  if ($Unattended) {
    Warn "Modo desatendido: fuerzo el update por git (git fetch + reset --hard a origin/main)."
  } else {
    $resp = Read-Host "Queres forzar el update igual (git pull + npm install + migrate)? [s/N]"
    if ($resp -notmatch '^[sSyY]') {
      Info "Cancelado por el usuario. Sin cambios."
      exit 0
    }
  }
}

# 4. Backup automatico antes de actualizar
if (-not $SkipBackup) {
  H1 "Backup automatico antes de actualizar..."
  $backupDir = Join-Path $InstallDir "backups"
  if (-not (Test-Path $backupDir)) { New-Item -ItemType Directory -Path $backupDir | Out-Null }
  $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
  $backupFile = Join-Path $backupDir "pre-update-$stamp.sql"
  # Buscar pg_dump
  $pgDump = $null
  foreach ($v in @("18","17","16","15","14")) {
    $cand = "C:\Program Files\PostgreSQL\$v\bin\pg_dump.exe"
    if (Test-Path $cand) { $pgDump = $cand; break }
  }
  if ($pgDump) {
    $envFile = Join-Path $backendDir ".env"
    $dbUrl = (Select-String -Path $envFile -Pattern "^DATABASE_URL=" | ForEach-Object { $_.Line -replace '^DATABASE_URL=','' })
    if ($dbUrl) {
      # Sacar parametros tipo ?schema=public que pg_dump no acepta
      $dbUrl = $dbUrl.Trim().Trim('"').Trim("'")
      $dbUrl = $dbUrl.Split('?')[0]
      Info "Generando backup: $backupFile"
      $oldErrPref2 = $ErrorActionPreference
      $ErrorActionPreference = 'Continue'
      try {
        & $pgDump --no-owner --no-acl --encoding=UTF8 -f $backupFile $dbUrl 2>&1 | ForEach-Object { Write-Host "    $_" }
        if ($LASTEXITCODE -eq 0) { Ok "Backup generado." } else { Warn "Backup fallo (codigo $LASTEXITCODE). Continuamos con cuidado." }
      } finally { $ErrorActionPreference = $oldErrPref2 }
    } else { Warn "No se pudo leer DATABASE_URL del .env. Sin backup automatico." }
  } else { Warn "pg_dump no encontrado. Sin backup automatico." }
}

# 5. Detener AgroCore (SOLO esta instancia)
H1 "Deteniendo AgroCore ($svcName / puerto $Puerto)..."
$svc = Get-Service -Name $svcName -ErrorAction SilentlyContinue
$svcInstalado = [bool]$svc
if ($svcInstalado) {
  Info "Deteniendo servicio $svcName..."
  try { Stop-Service -Name $svcName -Force -ErrorAction Stop; Ok "Servicio detenido." }
  catch { Warn "Stop-Service fallo: $($_.Exception.Message)." }
  Start-Sleep -Seconds 3
} else {
  Info "No hay servicio '$svcName' (esta instancia se arranca por VBS/npm)."
}
# Matar SOLO el node que escucha en este puerto. NO tocamos los node de otras
# instancias en la misma maquina (antes se mataban TODOS y se caia Demo+Borghi).
$conns = Get-NetTCPConnection -LocalPort $Puerto -State Listen -ErrorAction SilentlyContinue
if ($conns) {
  $conns.OwningProcess | Select-Object -Unique | ForEach-Object {
    try { Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue; Ok "Node en :$Puerto detenido (PID $_)." } catch {}
  }
  Start-Sleep -Seconds 2
} else {
  Info "Nada escuchando en :$Puerto (ya estaba detenido)."
}

# Pasos 6 y 7 envueltos: pase lo que pase (git/npm/migrate), el bloque final
# reinicia SIEMPRE el servicio para no dejar el sistema caido.
$updateError = $null
try {

# 6. Pull de la ultima version
H1 "Descargando ultima version..."
Push-Location $InstallDir
try {
  if (Test-Path ".git") {
    Info "git pull..."
    # Git escribe info por stderr ("From github.com/..."). Con ErrorActionPreference=Stop
    # PowerShell lo interpreta como excepcion y mata el script. Por eso aca cambiamos
    # temporalmente a Continue mientras corre git, y verificamos el exit code manualmente.
    $oldErrPref = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
      $gitOut = & git pull --ff-only 2>&1
      $gitOut | ForEach-Object { Write-Host "    $_" }
      if ($LASTEXITCODE -ne 0) {
        # Caso tipico en instancias cliente: hay cambios locales o el branch divergio,
        # entonces 'pull --ff-only' falla y antes el update quedaba colgado. Como las
        # instancias cliente NO deben tener cambios propios, forzamos la version publicada:
        # fetch + reset --hard al remoto. (El backup de la base ya se hizo en el paso 4.)
        Warn "git pull --ff-only fallo (exit $LASTEXITCODE). Forzando a la version publicada (reset --hard)..."
        $fetchOut = & git fetch origin 2>&1; $fetchOut | ForEach-Object { Write-Host "    $_" }
        if ($LASTEXITCODE -ne 0) {
          if ("$fetchOut" -match 'Authentication|could not read Username|terminal prompts disabled|403|401|fatal: Authentication failed') {
            throw "git fetch fallo por AUTENTICACION con GitHub. Si el update lo lanzo el boton (corre como SYSTEM) y el repo es privado, SYSTEM no tiene las credenciales de git. Solucion: corre la actualizacion a mano desde una PowerShell abierta como TU usuario (que si tiene las credenciales): powershell -ExecutionPolicy Bypass -File $InstallDir\Forzar-Actualizacion.ps1 -InstallDir `"$InstallDir`" -Servicio `"$svcName`" -Puerto $Puerto"
          }
          throw "git fetch fallo (exit $LASTEXITCODE)"
        }
        # Branch remoto por defecto: main (con fallback a master).
        $branch = "main"
        & git show-ref --verify --quiet refs/remotes/origin/main
        if ($LASTEXITCODE -ne 0) { $branch = "master" }
        & git reset --hard "origin/$branch" 2>&1 | ForEach-Object { Write-Host "    $_" }
        if ($LASTEXITCODE -ne 0) { throw "git reset --hard fallo (exit $LASTEXITCODE)" }
        Ok "Codigo forzado a origin/$branch."
      }
      Info "Actualizando submodulos (web/img, manual, etc)..."
      $subOut = & git submodule update --init --recursive 2>&1
      $subOut | ForEach-Object { Write-Host "    $_" }
      # No abortamos por error de submodulo, solo avisamos
      if ($LASTEXITCODE -ne 0) { Warn "git submodule update salio con codigo $LASTEXITCODE (continuamos igual)" }
    } finally {
      $ErrorActionPreference = $oldErrPref
    }
    Ok "Codigo actualizado."
  } else {
    Warn "No es un repositorio git. Descargando ZIP de la ultima release..."
    $zipUrl = "https://github.com/$repoSlug/archive/refs/tags/v$latestVersion.zip"
    $zipPath = "$env:TEMP\agrocore-update.zip"
    Invoke-WebRequest -Uri $zipUrl -OutFile $zipPath -UseBasicParsing
    Info "Extrayendo..."
    Expand-Archive -Path $zipPath -DestinationPath "$env:TEMP\agrocore-extract" -Force
    # Copiar archivos sin pisar .env ni node_modules
    $extractRoot = Get-ChildItem "$env:TEMP\agrocore-extract" -Directory | Select-Object -First 1
    Copy-Item -Path "$($extractRoot.FullName)\*" -Destination $InstallDir -Recurse -Force -Exclude @("node_modules",".env")
    Remove-Item $zipPath, "$env:TEMP\agrocore-extract" -Recurse -Force
    Ok "Codigo extraido."
  }
} finally { Pop-Location }

# 7. Reinstalar deps + migraciones
H1 "Actualizando dependencias..."
Push-Location $backendDir
try {
  # Mismo issue que con git: npm y prisma escriben info por stderr y con
  # ErrorActionPreference=Stop el script muere. Cambiamos a Continue mientras
  # corren estos comandos y verificamos LASTEXITCODE a mano.
  $oldErrPref = $ErrorActionPreference
  $ErrorActionPreference = 'Continue'
  try {
    Info "npm install (puede tardar 1-3 minutos)..."
    & npm install --omit=dev --no-audit --no-fund --loglevel=error 2>&1 | ForEach-Object { Write-Host "    $_" }
    if ($LASTEXITCODE -ne 0) { Warn "npm install fallo (exit $LASTEXITCODE). Sigo igual: los deps viejos suelen alcanzar." }
    else { Ok "Dependencias actualizadas." }

    Info "Aplicando migraciones de base..."
    & npx prisma migrate deploy 2>&1 | ForEach-Object { Write-Host "    $_" }
    if ($LASTEXITCODE -ne 0) { Warn "prisma migrate deploy fallo (exit $LASTEXITCODE). Intento db push como respaldo." }
    else { Ok "Migraciones aplicadas." }

    # Sincronizar cualquier cambio de schema que no este en una migracion formal.
    # Algunos campos agregados por db push en dev tambien necesitan correr aca.
    # Es idempotente: si no hay cambios, no hace nada.
    Info "Sincronizando schema de la base (db push)..."
    & npx prisma db push --accept-data-loss --skip-generate 2>&1 | ForEach-Object { Write-Host "    $_" }
    if ($LASTEXITCODE -ne 0) { Warn "db push fallo (codigo $LASTEXITCODE), continuamos igual." } else { Ok "Schema sincronizado." }

    Info "Regenerando Prisma Client..."
    # En Windows, si algun node todavia tiene tomado query_engine-windows.dll.node,
    # 'prisma generate' falla con EPERM al renombrar. Lo hacemos ROBUSTO:
    #  1) matamos cualquier node residual de ESTA instancia (por puerto),
    #  2) limpiamos .tmp huerfanos del cliente,
    #  3) reintentamos hasta 4 veces con pausa.
    $prismaClientDir = Join-Path $backendDir "node_modules\.prisma\client"
    $genOk = $false
    for ($try = 1; $try -le 4; $try++) {
      # Asegurar que no quede node escuchando en este puerto (libera el .dll.node)
      $c2 = Get-NetTCPConnection -LocalPort $Puerto -State Listen -ErrorAction SilentlyContinue
      if ($c2) { $c2.OwningProcess | Select-Object -Unique | ForEach-Object { try { Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue } catch {} }; Start-Sleep -Seconds 2 }
      # Borrar temporales huerfanos que dejan los intentos fallidos
      if (Test-Path $prismaClientDir) {
        Get-ChildItem $prismaClientDir -Filter "*.tmp*" -ErrorAction SilentlyContinue | ForEach-Object { try { Remove-Item $_.FullName -Force -ErrorAction SilentlyContinue } catch {} }
      }
      & npx prisma generate 2>&1 | ForEach-Object { Write-Host "    $_" }
      if ($LASTEXITCODE -eq 0) { $genOk = $true; break }
      Warn "prisma generate fallo (intento $try/4, codigo $LASTEXITCODE). Reintento en 4s..."
      Start-Sleep -Seconds 4
    }
    if ($genOk) { Ok "Prisma Client OK." }
    else { Warn "prisma generate NO pudo completarse tras 4 intentos. El servicio se reiniciara igual; si un modulo nuevo falla con 'findMany', volve a correr el actualizador con el sistema detenido." }
  } finally {
    $ErrorActionPreference = $oldErrPref
  }
} finally { Pop-Location }

} catch {
  # Algo fallo en el pull/deps/migraciones. NO cortamos: logueamos y de todas formas
  # reiniciamos el servicio abajo, para que el sistema NUNCA quede caido por un update.
  $updateError = $_
  Err "Fallo durante la actualizacion: $($_.Exception.Message)"
  Warn "Reinicio el servicio igual para no dejar el sistema caido."
}

# 8. Reiniciar AgroCore (SIEMPRE, aunque algo haya fallado arriba)
Restart-Instance

# 9. Verificar que vuelve a responder
Info "Verificando que el sistema responde (hasta 60 segundos)..."
$timeout = 60
$started = $false
for ($i = 0; $i -lt $timeout; $i++) {
  try {
    $r = Invoke-RestMethod -Uri "http://localhost:$Puerto/api/system/version" -TimeoutSec 2 -ErrorAction Stop
    $started = $true
    Ok "Sistema respondiendo en version $($r.version)"
    break
  } catch {
    Start-Sleep -Seconds 1
  }
}
if (-not $started) {
  Err "El sistema no respondio en $timeout segundos."
  if ($script:UpdateLog) { Err "Detalle del update en: $script:UpdateLog" }
  Err "Logs del backend en: $InstallDir\logs\backend-err.log"
  try { Stop-Transcript | Out-Null } catch {}
  Pause-IfInteractive "Presiona Enter"
  exit 5
}

if ($updateError) {
  H1 "[!] Actualizacion terminada CON ADVERTENCIAS"
  Warn "El sistema quedo ARRIBA, pero hubo un error durante el proceso:"
  Warn "  $($updateError.Exception.Message)"
  if ($script:UpdateLog) { Warn "  Revisa el detalle en: $script:UpdateLog" }
} else {
  H1 "[OK] Actualizacion completada"
  Ok "AgroCore actualizado a la ultima version."
}
Info "Abri el navegador en http://localhost:$Puerto para verlo."
try { Stop-Transcript | Out-Null } catch {}
Pause-IfInteractive "Presiona Enter para salir"
