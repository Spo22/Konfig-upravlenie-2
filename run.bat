@echo off
setlocal
pushd "%~dp0"
if defined PYTHON (
    "%PYTHON%" -m src %*
) else (
    py -3.10 -m src %*
)
set "result=%errorlevel%"
popd
exit /b %result%
