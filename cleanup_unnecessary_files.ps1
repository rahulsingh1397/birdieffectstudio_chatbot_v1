# Cleanup Script - Remove Unnecessary Files
# This script removes all frontend-related files and redundant documentation

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Birdieffect Studios Chatbot Cleanup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$filesToRemove = @(
    # Frontend directory (entire)
    "frontend",
    
    # Extraction script (no longer needed)
    "extract_docx.py",
    "extracted.txt",
    
    # Original business document (content now in knowledge_base/faqs.txt)
    "Birdieffect Studios.txt",
    
    # Redundant documentation files
    "ARCHITECTURE_DIAGRAMS.md",
    "GETTING_STARTED.md",
    "PROJECT_SUMMARY.md",
    "QUICKSTART.md",
    "DEPLOYMENT.md"
)

Write-Host "Files/Folders to be removed:" -ForegroundColor Yellow
foreach ($item in $filesToRemove) {
    Write-Host "  - $item" -ForegroundColor Gray
}

Write-Host ""
$confirm = Read-Host "Do you want to proceed with cleanup? (y/n)"

if ($confirm -eq "y" -or $confirm -eq "Y") {
    Write-Host ""
    Write-Host "Starting cleanup..." -ForegroundColor Green
    
    foreach ($item in $filesToRemove) {
        $path = Join-Path (Get-Location) $item
        
        if (Test-Path $path) {
            try {
                if (Test-Path $path -PathType Container) {
                    Remove-Item -Path $path -Recurse -Force
                    Write-Host "✓ Removed folder: $item" -ForegroundColor Green
                } else {
                    Remove-Item -Path $path -Force
                    Write-Host "✓ Removed file: $item" -ForegroundColor Green
                }
            } catch {
                Write-Host "✗ Failed to remove: $item" -ForegroundColor Red
                Write-Host "  Error: $_" -ForegroundColor Red
            }
        } else {
            Write-Host "⊘ Not found: $item" -ForegroundColor Gray
        }
    }
    
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "Cleanup Complete!" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Remaining essential files:" -ForegroundColor Green
    Write-Host "  ✓ backend/ - Core chatbot backend" -ForegroundColor White
    Write-Host "  ✓ knowledge_base/ - FAQ knowledge base" -ForegroundColor White
    Write-Host "  ✓ README.md - Main documentation" -ForegroundColor White
    Write-Host "  ✓ FAQ_BACKEND_GUIDE.md - FAQ guide" -ForegroundColor White
    Write-Host "  ✓ ARCHITECTURE.md - System architecture" -ForegroundColor White
    Write-Host "  ✓ FINAL_SUMMARY.md - Project summary" -ForegroundColor White
    Write-Host "  ✓ setup.ps1 - Setup script" -ForegroundColor White
    Write-Host "  ✓ test_faq_chatbot.py - Test suite" -ForegroundColor White
    Write-Host "  ✓ Birdieffect Studios.docx - Original document" -ForegroundColor White
    Write-Host ""
    
} else {
    Write-Host ""
    Write-Host "Cleanup cancelled." -ForegroundColor Yellow
}
