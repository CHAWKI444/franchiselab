$OdooBin = "C:\Users\chawk\chawki1444\odoo-17.0\odoo-bin"
$Config = "C:\Users\chawk\chawki1444\odoo-17.0\debian\odoo.conf"
$Python = "C:\Users\chawk\chawki1444\odoo-venv\Scripts\python.exe"

# Must match odoo.conf (db_host / db_port)
$pgHost = "127.0.0.1"
$pgPort = 5432
try {
    $tcp = New-Object System.Net.Sockets.TcpClient
    $tcp.Connect($pgHost, $pgPort)
    $tcp.Close()
} catch {
    Write-Host "ERREUR: PostgreSQL n'ecoute pas sur ${pgHost}:${pgPort} (connection refused)." -ForegroundColor Red
    Write-Host "Demarrez PostgreSQL: Services Windows (services.msc) -> service PostgreSQL -> Demarrer." -ForegroundColor Yellow
    Write-Host "Ou en admin PowerShell: Get-Service *postgres* | Format-Table Status,Name ; Start-Service 'postgresql-x64-XX'" -ForegroundColor Yellow
    Write-Host "Verifiez aussi odoo.conf: db_host, db_port, db_user, db_password." -ForegroundColor Yellow
    exit 1
}

Write-Host "Lancement Odoo + Tashafi..." -ForegroundColor Cyan

& $Python $OdooBin `
    -c $Config `
    -d tashafi_db `
    -u tashafi_website,tashafi_booking,tashafi_chatbot,tashafi_livechat `
    --without-demo=all `
    --max-cron-threads=1