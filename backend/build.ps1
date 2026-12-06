# PromptBox oneDir 打包脚本（在 backend/ 下执行）
# 正式版：.\build.ps1        → backend\dist\PromptBox\，运行期数据固定放 %LOCALAPPDATA%\PromptBox
# 测试版：.\build.ps1 -Test  → backend\dist\PromptBoxTest\，运行期数据（data.db / log）在 exe 同级
param(
    [switch]$Test
)

$ErrorActionPreference = 'Stop'
$buildName = if ($Test) { 'PromptBoxTest' } else { 'PromptBox' }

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

    # spec 通过该环境变量决定 exe 与产物目录名；构建后恢复，避免影响后续正式构建
    $previousBuildName = $env:PROMPTBOX_BUILD_NAME
    try {
        $env:PROMPTBOX_BUILD_NAME = $buildName
        uv run pyinstaller --noconfirm PromptBox.spec
        if ($LASTEXITCODE -ne 0) { throw 'PyInstaller 打包失败' }
    }
    finally {
        if ($null -eq $previousBuildName) {
            if (Test-Path Env:\PROMPTBOX_BUILD_NAME) { Remove-Item Env:\PROMPTBOX_BUILD_NAME }
        }
        else {
            $env:PROMPTBOX_BUILD_NAME = $previousBuildName
        }
    }

    $distDir = Join-Path $PSScriptRoot "dist\$buildName"
    if ($Test) {
        # config.py 依据该标记切换到 exe 同级数据目录
        Set-Content -Path (Join-Path $distDir '_internal\build_mode.txt') -Value 'test' -Encoding ascii
    }

    $exePath = Join-Path $distDir "$buildName.exe"
    Write-Host "打包完成：$exePath"
}
finally {
    Pop-Location
}
