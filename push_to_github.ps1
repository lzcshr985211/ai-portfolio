# One-shot: create repo if missing, then push ai-portfolio to GitHub.
# A Git Credential Manager window may pop up: click "Sign in with your browser" and authorize.
$ErrorActionPreference = 'Stop'
Set-Location 'C:\Users\lenovo\Documents\deepseek-harness\default-workspace\ai-portfolio'

$cred = "protocol=https`nhost=github.com`n`n" | git credential fill 2>$null
if (-not $cred) { Write-Output 'NO_CRED - please finish the sign-in dialog'; exit 1 }
$cred | git credential approve 2>$null

$pairs = @{}
foreach ($line in ($cred -split "`n")) {
    $i = $line.IndexOf('=')
    if ($i -gt 0) { $pairs[$line.Substring(0, $i)] = $line.Substring($i + 1).Trim() }
}
$t = $pairs['password']
$h = @{ Authorization = "token $t"; 'User-Agent' = 'dsh-agent'; Accept = 'application/vnd.github+json' }

try {
    $r = Invoke-RestMethod -Uri 'https://api.github.com/repos/lzcshr985211/ai-portfolio' -Headers $h -TimeoutSec 30 -ErrorAction Stop
    Write-Output "REPO EXISTS: $($r.html_url)"
} catch {
    $code = $_.Exception.Response.StatusCode.value__
    if ($code -eq 404) {
        $body = @{ name = 'ai-portfolio'; description = 'AI Agent portfolio: meeting-minutes agent + job-radar agent'; private = $false } | ConvertTo-Json
        $new = Invoke-RestMethod -Method Post -Uri 'https://api.github.com/user/repos' -Headers $h -Body $body -ContentType 'application/json' -TimeoutSec 30
        Write-Output "REPO CREATED: $($new.html_url)"
    } else {
        Write-Output "API FAIL $code"; exit 1
    }
}

git push -u origin main 2>&1 | Write-Output
Write-Output 'PUSH DONE'
