# Sync workspace source (D:\work\seo-image-prompt-suite) to Antigravity Global Skill and run all self-tests.
$ErrorActionPreference = "Stop"

$SourceRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$TargetRoot = "C:\Users\Admin\.gemini\config\skills\seo-image-prompt-suite"
$PythonExe  = "C:\Python314\python.exe"

Write-Host "[1/4] Preparing target directories at $TargetRoot..."
New-Item -ItemType Directory -Force -Path "$TargetRoot\references", "$TargetRoot\scripts" | Out-Null

Write-Host "[2/4] Copying SKILL.md and reference docs (00..07)..."
Copy-Item -LiteralPath (Join-Path $SourceRoot "SKILL.md") -Destination (Join-Path $TargetRoot "SKILL.md") -Force
$RefFiles = Get-ChildItem -Path $SourceRoot -Filter "*.md" -File | Where-Object { $_.Name -ne "SKILL.md" } | Sort-Object Name
foreach ($f in $RefFiles) {
    Copy-Item -LiteralPath $f.FullName -Destination (Join-Path "$TargetRoot\references" $f.Name) -Force
    Write-Host "  - references\$($f.Name)"
}

Write-Host "[3/4] Copying executable scripts..."
$ScriptFiles = Get-ChildItem -Path (Join-Path $SourceRoot "scripts") -File | Sort-Object Name
foreach ($s in $ScriptFiles) {
    Copy-Item -LiteralPath $s.FullName -Destination (Join-Path "$TargetRoot\scripts" $s.Name) -Force
    Write-Host "  - scripts\$($s.Name)"
}

Write-Host "[4/4] Running all 3 self-tests from installed Global Skill..."
$Tests = @(
    "validate_canonical.py",
    "audit_web_seo_cwv.py",
    "render_pipeline_helpers.py"
)
foreach ($t in $Tests) {
    Write-Host "  -> Running $t --self-test"
    & $PythonExe (Join-Path "$TargetRoot\scripts" $t) --self-test
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Self-test FAILED: $t (exit $LASTEXITCODE)"
        exit $LASTEXITCODE
    }
}

Write-Host "[SYNC & VERIFY PASSED 100%]"
