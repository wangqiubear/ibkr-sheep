@echo off
setlocal

set "PROJECT_ROOT=%~dp0.."
set "GATEWAY_ROOT=%PROJECT_ROOT%\private\ibkr\gateway"

if not exist "%GATEWAY_ROOT%" (
    echo [ERROR] Gateway not found at %GATEWAY_ROOT%
    exit /b 1
)

cd /d "%GATEWAY_ROOT%"

set "CONFIG_PATH=%GATEWAY_ROOT%\root\"
set "RUNTIME_PATH=%CONFIG_PATH%;dist\ibgroup.web.core.iblink.router.clientportal.gw.jar;build\lib\runtime\*"

echo [IBKR Gateway] Starting...
echo   Gateway root : %GATEWAY_ROOT%

java -server ^
    -Dvertx.disableDnsResolver=true ^
    -Djava.net.preferIPv4Stack=true ^
    -Dvertx.logger-delegate-factory-class-name=io.vertx.core.logging.SLF4JLogDelegateFactory ^
    -Dnologback.statusListenerClass=ch.qos.logback.core.status.OnConsoleStatusListener ^
    -Dnolog4j.debug=true ^
    -Dnolog4j2.debug=true ^
    -classpath "%RUNTIME_PATH%" ^
    ibgroup.web.core.clientportal.gw.GatewayStart

endlocal
