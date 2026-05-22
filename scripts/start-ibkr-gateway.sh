#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
GATEWAY_ROOT="$PROJECT_ROOT/private/ibkr/gateway"

if [ ! -d "$GATEWAY_ROOT" ]; then
    echo "[ERROR] Gateway not found at $GATEWAY_ROOT"
    exit 1
fi

cd "$GATEWAY_ROOT"

CONFIG_PATH="$GATEWAY_ROOT/root/"

# Detect OS for classpath separator
case "$(uname -s)" in
    CYGWIN*|MINGW*|MSYS*) CP_SEP=";" ;;
    *) CP_SEP=":" ;;
esac

RUNTIME_PATH="${CONFIG_PATH}${CP_SEP}dist/ibgroup.web.core.iblink.router.clientportal.gw.jar${CP_SEP}build/lib/runtime/*"

echo "[IBKR Gateway] Starting..."
echo "  Gateway root : $GATEWAY_ROOT"

java -server \
    -Dvertx.disableDnsResolver=true \
    -Djava.net.preferIPv4Stack=true \
    -Dvertx.logger-delegate-factory-class-name=io.vertx.core.logging.SLF4JLogDelegateFactory \
    -Dnologback.statusListenerClass=ch.qos.logback.core.status.OnConsoleStatusListener \
    -Dnolog4j.debug=true \
    -Dnolog4j2.debug=true \
    -cp "${RUNTIME_PATH}" \
    ibgroup.web.core.clientportal.gw.GatewayStart
