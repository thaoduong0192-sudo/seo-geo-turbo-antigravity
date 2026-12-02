# =============================================================================
# 1-Click Skill Installer & Updater: autonomous-seo-geo-engine v4.0
# Safe with Windows Directory Junctions (Zero Nested Folder Duplication, Zero Daemon Activation)
# =============================================================================
param(
    [string]$WorkspaceRoot = "D:\Antigravity"
)

$ErrorActionPreference = "Stop"
$SkillName = "autonomous-seo-geo-engine"
$SourceSkillDir = Join-Path $PSScriptRoot "skills\$SkillName"

if (-not (Test-Path (Join-Path $SourceSkillDir "SKILL.md"))) {
    throw "Khong tim thay SKILL.md tai: $SourceSkillDir"
}

function Copy-SkillClean {
    param([string]$Src, [string]$Dest)
    if (Test-Path $Dest) {
        # Xoa ban cu (giu nguyen neu cha la Junction) va chong nhan ban thu muc long nhau
        Get-ChildItem -Path $Dest -Force | Remove-Item -Recurse -Force
    } else {
        New-Item -ItemType Directory -Force -Path $Dest | Out-Null
    }
    Get-ChildItem -Path $Src -Force | ForEach-Object {
        Copy-Item -Path $_.FullName -Destination $Dest -Recurse -Force
    }
}

$InstalledPaths = @()

# 1. Cap nhat Workspace Antigravity neu ton tai (VD: D:\Antigravity\_agent\skills)
if (Test-Path $WorkspaceRoot) {
    $WsSkillsRoot = Join-Path $WorkspaceRoot "_agent\skills"
    New-Item -ItemType Directory -Force -Path $WsSkillsRoot | Out-Null
    $WsDest = Join-Path $WsSkillsRoot $SkillName
    Copy-SkillClean -Src $SourceSkillDir -Dest $WsDest
    $InstalledPaths += (Resolve-Path $WsDest).Path
    Write-Host "[+] Da cap nhat Skill vao Workspace: $WsDest" -ForegroundColor Green
}

# 2. Cap nhat Global Antigravity (~/.gemini/config/skills & ~/.gemini/antigravity/skills) neu KHONG trung Junction voi Workspace
$GlobalCandidates = @(
    (Join-Path $env:USERPROFILE ".gemini\config\skills"),
    (Join-Path $env:USERPROFILE ".gemini\antigravity\skills"),
    (Join-Path $env:USERPROFILE ".agents\skills")
)

foreach ($RootDir in $GlobalCandidates) {
    if (-not (Test-Path (Split-Path $RootDir -Parent))) { continue }
    New-Item -ItemType Directory -Force -Path $RootDir | Out-Null
    $DestDir = Join-Path $RootDir $SkillName
    $RealTargetCheck = $null
    if (Test-Path $DestDir) {
        $RealTargetCheck = (Get-Item $DestDir).FullName
        # Kiem tra xem cha co phai ReparsePoint (Junction) tro ve Workspace da cap nhat chua
        $ParentItem = Get-Item $RootDir -Force
        if (($ParentItem.Attributes -band [IO.FileAttributes]::ReparsePoint) -and ($InstalledPaths.Count -gt 0)) {
            Write-Host "[=] Bo qua sao chep trung qua Junction: $DestDir" -ForegroundColor Cyan
            continue
        }
    }
    Copy-SkillClean -Src $SourceSkillDir -Dest $DestDir
    Write-Host "[+] Da cap nhat Skill vao Global: $DestDir" -ForegroundColor Green
}

Write-Host "`n[HOAN TAT] Da cap nhat thanh cong '$SkillName' v4.0 (12 quy trinh SEO & GEO)!" -ForegroundColor Green
