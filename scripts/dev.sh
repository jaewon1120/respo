#!/usr/bin/env bash
# 개발 서버(Backend/Frontend/Nginx) 통합 제어 스크립트
#
# 사용법 (프로젝트 루트에서, 또는 어디서든):
#   ./scripts/dev.sh start    # 셋 다 기동
#   ./scripts/dev.sh stop     # 셋 다 종료
#   ./scripts/dev.sh status   # 각 서버 실행 상태 확인
#   ./scripts/dev.sh logs     # 백엔드/프론트엔드/nginx 로그 최근 내용 보기
#   ./scripts/dev.sh logs -f  # 위 로그를 실시간으로 추적(tail -f)
#
# start/stop/restart/start-backend/start-frontend/start-nginx 실행 이력은
# logs/dev-actions.log에 타임스탬프와 함께 남는다.
#
# Backend/Frontend는 PowerShell Start-Process(-WindowStyle Hidden)로 완전히 별도의
# 콘솔에 띄운다. 단순히 bash에서 `&`로 백그라운드로 돌리면 Windows에서는 콘솔이
# 완전히 분리되지 않아, npm(vite)이 raw-mode로 키 입력을 가로채 실행한 터미널에
# 아무것도 입력되지 않는 문제가 있었다. Start-Process는 매번 실제 Windows PID를
# 그대로 돌려주므로 PID 파일에는 처음부터 네이티브 PID가 저장된다.
# Nginx는 자체 PID 파일(nginx/logs/dev-nginx.pid)과 `-s stop`을 그대로 활용한다.
# `//`는 Git Bash가 `/PID`, `/T`, `/F` 같은 인자를 경로로 오인해 변환하는 것을 막기 위한 표기다.

set -uo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOG_DIR="$ROOT_DIR/logs"
PID_DIR="$LOG_DIR/pids"
NGINX_PID_FILE="$ROOT_DIR/nginx/logs/dev-nginx.pid"
WIN_ROOT_DIR="$(cygpath -w "$ROOT_DIR")"
WIN_LOG_DIR="$(cygpath -w "$LOG_DIR")"
WIN_START_SCRIPT="$(cygpath -w "$ROOT_DIR/scripts/start-detached.ps1")"

mkdir -p "$LOG_DIR" "$PID_DIR"

ACTIONS_LOG="$LOG_DIR/dev-actions.log"

# --- 공용 함수 ---

# 화면에 출력하는 동시에 dev-actions.log에 타임스탬프와 함께 남긴다.
# (start/stop처럼 상태를 바꾸는 명령의 실행 이력만 남기고, status/logs 같은
#  단순 조회성 명령은 남기지 않는다.)
log() {
    echo "$*"
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" >> "$ACTIONS_LOG"
}

win_pid_alive() {
    local win_pid="$1"
    [[ -n "$win_pid" ]] || return 1
    tasklist //FI "PID eq $win_pid" 2>/dev/null | grep -q "\b$win_pid\b"
}

is_running() {
    local pid_file="$1"
    [[ -f "$pid_file" ]] || return 1
    win_pid_alive "$(cat "$pid_file")"
}

kill_tree() {
    local win_pid="$1"
    taskkill //PID "$win_pid" //T //F >/dev/null 2>&1
}

# scripts/start-detached.ps1을 통해 cmd.exe /c "<command>"를 숨겨진 새 콘솔에서
# 실행하고, 생성된 프로세스의 실제 Windows PID를 pid_file에 기록한다.
# (PID를 bash 파이프로 돌려받으면, 계속 살아있는 서버 프로세스가 그 파이프
#  핸들을 물려받아 파이프가 안 닫히고 bash가 영원히 멈추는 문제가 있었다.
#  그래서 파일에 직접 쓰는 방식으로 바꿨다.)
start_detached() {
    local work_dir="$1" command="$2" stdout_log="$3" stderr_log="$4" pid_file="$5"
    rm -f "$pid_file"
    powershell -NoProfile -NonInteractive -ExecutionPolicy Bypass \
        -File "$WIN_START_SCRIPT" \
        -WorkDir "$work_dir" -Command "$command" \
        -StdOutLog "$stdout_log" -StdErrLog "$stderr_log" \
        -PidFile "$(cygpath -w "$pid_file")" \
        >/dev/null 2>&1
}

# --- Backend ---

start_backend() {
    if is_running "$PID_DIR/backend.pid"; then
        log "[backend]  이미 실행 중 (PID $(cat "$PID_DIR/backend.pid"))"
        return
    fi
    start_detached "$WIN_ROOT_DIR\\Backend" "uv run uvicorn app.main:app --reload --port 8000" \
        "$WIN_LOG_DIR\\backend.log" "$WIN_LOG_DIR\\backend.err.log" "$PID_DIR/backend.pid"
    log "[backend]  시작됨 (PID $(cat "$PID_DIR/backend.pid"), 로그: logs/backend.log)"
}

stop_backend() {
    if ! is_running "$PID_DIR/backend.pid"; then
        log "[backend]  실행 중이 아님"
        rm -f "$PID_DIR/backend.pid"
        return
    fi
    kill_tree "$(cat "$PID_DIR/backend.pid")"
    rm -f "$PID_DIR/backend.pid"
    log "[backend]  종료됨"
}

status_backend() {
    if is_running "$PID_DIR/backend.pid"; then
        echo "[backend]  실행 중 (PID $(cat "$PID_DIR/backend.pid"), http://localhost:8000)"
    else
        echo "[backend]  중지됨"
    fi
}

# --- Frontend ---

start_frontend() {
    if is_running "$PID_DIR/frontend.pid"; then
        log "[frontend] 이미 실행 중 (PID $(cat "$PID_DIR/frontend.pid"))"
        return
    fi
    start_detached "$WIN_ROOT_DIR\\Frontend" "npm run dev" \
        "$WIN_LOG_DIR\\frontend.log" "$WIN_LOG_DIR\\frontend.err.log" "$PID_DIR/frontend.pid"
    log "[frontend] 시작됨 (PID $(cat "$PID_DIR/frontend.pid"), 로그: logs/frontend.log)"
}

stop_frontend() {
    if ! is_running "$PID_DIR/frontend.pid"; then
        log "[frontend] 실행 중이 아님"
        rm -f "$PID_DIR/frontend.pid"
        return
    fi
    kill_tree "$(cat "$PID_DIR/frontend.pid")"
    rm -f "$PID_DIR/frontend.pid"
    log "[frontend] 종료됨"
}

status_frontend() {
    if is_running "$PID_DIR/frontend.pid"; then
        echo "[frontend] 실행 중 (PID $(cat "$PID_DIR/frontend.pid"), http://localhost:5173)"
    else
        echo "[frontend] 중지됨"
    fi
}

# --- Nginx ---

start_nginx() {
    if [[ -f "$NGINX_PID_FILE" ]] && win_pid_alive "$(cat "$NGINX_PID_FILE")"; then
        log "[nginx]    이미 실행 중 (PID $(cat "$NGINX_PID_FILE"))"
        return
    fi
    # Windows용 nginx는 Unix와 달리 자체적으로 daemonize(포그라운드 분리)하지
    # 않아서 그냥 실행하면 셸이 계속 붙잡힌다. backend/frontend와 동일하게
    # start_detached로 숨겨진 콘솔에 분리해서 띄운다. (nginx 자신의 PID는
    # nginx가 스스로 관리하는 $NGINX_PID_FILE로 확인하므로, start_detached가
    # 반환하는 PID 파일은 사용하지 않는다.)
    start_detached "$WIN_ROOT_DIR" "nginx -p . -c nginx/dev.conf" \
        "$WIN_LOG_DIR\\nginx-launch.log" "$WIN_LOG_DIR\\nginx-launch.err.log" \
        "$PID_DIR/nginx-launcher.pid"
    sleep 1
    if [[ -f "$NGINX_PID_FILE" ]] && win_pid_alive "$(cat "$NGINX_PID_FILE")"; then
        log "[nginx]    시작됨 (PID $(cat "$NGINX_PID_FILE"))"
    else
        log "[nginx]    시작 실패 (nginx/logs/dev-error.log 확인)"
    fi
}

stop_nginx() {
    if [[ ! -f "$NGINX_PID_FILE" ]] || ! win_pid_alive "$(cat "$NGINX_PID_FILE")"; then
        log "[nginx]    실행 중이 아님"
        return
    fi
    (cd "$ROOT_DIR" && nginx -p . -c nginx/dev.conf -s stop)
    log "[nginx]    종료됨"
}

status_nginx() {
    if [[ -f "$NGINX_PID_FILE" ]] && win_pid_alive "$(cat "$NGINX_PID_FILE")"; then
        echo "[nginx]    실행 중 (PID $(cat "$NGINX_PID_FILE"), http://localhost:8080)"
    else
        echo "[nginx]    중지됨"
    fi
}

# --- 로그 ---

# 존재하는 로그 파일만 모아서 반환한다 (아직 한 번도 안 띄운 서버의 로그는 없을 수 있다).
log_files() {
    local f
    for f in \
        "$LOG_DIR/backend.log" "$LOG_DIR/backend.err.log" \
        "$LOG_DIR/frontend.log" "$LOG_DIR/frontend.err.log" \
        "$ROOT_DIR/nginx/logs/dev-access.log" "$ROOT_DIR/nginx/logs/dev-error.log"
    do
        [[ -f "$f" ]] && echo "$f"
    done
}

show_logs() {
    local follow="${1:-}"
    local files
    files="$(log_files)"
    if [[ -z "$files" ]]; then
        echo "로그 파일이 아직 없습니다. 먼저 서버를 한 번 이상 기동하세요."
        return
    fi
    if [[ "$follow" == "-f" ]]; then
        tail -n 20 -f $files
    else
        tail -n 30 $files
    fi
}

# --- 명령 처리 ---

cmd="${1:-}"
# start/stop/restart/start-* 처럼 상태를 바꾸는 명령만 실행 이력을 남긴다.
case "$cmd" in
    start|stop|restart|start-backend|start-frontend|start-nginx)
        log "=== dev.sh $cmd 실행 ==="
        ;;
esac

case "$cmd" in
    start)
        start_backend
        start_frontend
        start_nginx
        log ""
        log "브라우저에서 http://localhost:8080 접속"
        ;;
    stop)
        stop_nginx
        stop_frontend
        stop_backend
        ;;
    status)
        status_backend
        status_frontend
        status_nginx
        ;;
    restart)
        "$0" stop
        "$0" start
        ;;
    start-backend)
        start_backend
        ;;
    start-frontend)
        start_frontend
        ;;
    start-nginx)
        start_nginx
        ;;
    logs)
        show_logs "${2:-}"
        ;;
    *)
        echo "사용법: $0 {start|stop|status|restart|start-backend|start-frontend|start-nginx|logs [-f]}"
        exit 1
        ;;
esac
