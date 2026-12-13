Set-Location -LiteralPath 'C:\Users\Utilisateur\dev\perso\cpp\poker\sparringpoker-site'

$python = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python313\python.exe'
$outputDir = Join-Path $env:USERPROFILE 'SparringPoker\seo-results'
$bingKey = Read-Host 'Bing Webmaster API key' -AsSecureString

try {
    $env:BING_WEBMASTER_API_KEY = [System.Net.NetworkCredential]::new('', $bingKey).Password
    & $python -B .\scripts\_seo\bing_keyword_research.py `
        --keywords .\scripts\_seo\keywords_next.txt `
        --start-date 2026-09-12 --end-date 2026-12-10 `
        --related --output-dir $outputDir
} finally {
    Remove-Item Env:\BING_WEBMASTER_API_KEY -ErrorAction SilentlyContinue
    $bingKey.Dispose()
}