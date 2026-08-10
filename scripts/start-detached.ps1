# 지정한 명령을 숨겨진 새 콘솔(cmd.exe)에서 완전히 분리해 실행하고,
# 생성된 프로세스의 실제 Windows PID를 PidFile에 기록한다.
#
# PID를 표준출력(파이프)으로 돌려주지 않는 이유: Start-Process로 띄운 서버(및 그
# 자식 프로세스들)가 이 PowerShell 프로세스의 표준출력 핸들(파이프)을 그대로
# 물려받는다. 서버는 계속 살아있는 프로세스라 파이프의 쓰기 쪽이 절대 닫히지
# 않고, 그러면 bash에서 `$(...)`로 출력을 받는 쪽이 영원히 멈춘다. 이를 피하기
# 위해 PID는 파일에 직접 쓰고, bash는 그 파일을 읽기만 한다.
param(
    [Parameter(Mandatory = $true)][string]$WorkDir,
    [Parameter(Mandatory = $true)][string]$Command,
    [Parameter(Mandatory = $true)][string]$StdOutLog,
    [Parameter(Mandatory = $true)][string]$StdErrLog,
    [Parameter(Mandatory = $true)][string]$PidFile
)

$p = Start-Process -FilePath 'cmd.exe' -ArgumentList '/c', $Command `
    -WorkingDirectory $WorkDir -WindowStyle Hidden `
    -RedirectStandardOutput $StdOutLog -RedirectStandardError $StdErrLog `
    -PassThru

Set-Content -Path $PidFile -Value $p.Id -NoNewline
