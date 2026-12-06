# PromptBox oneDir 打包脚本（在 backend/ 下执行）
# 产物：backend\dist\PromptBox\；data.db 与 log\ 首次运行在 exe 同级生成
$ErrorActionPreference = 'Stop'

Push-Location $PSScriptRoot
try {
    Push-Location ..\frontend
    try {
        pnpm build
        if ($LASTEXITCODE -ne 0) { throw '前端构建失败' }
    }
    finally {
        Pop-Location
    }

    uv run pyinstaller --noconfirm PromptBox.spec
    if ($LASTEXITCODE -ne 0) { throw 'PyInstaller 打包失败' }

    Write-Host "打包完成：$PSScriptRoot\dist\PromptBox\PromptBox.exe"
}
finally {
    Pop-Location
}
