@echo off
setlocal
set "JAVA_HOME=C:\Users\Ibeet\.jdks\temurin-21"
set "PATH=%JAVA_HOME%\bin;%PATH%"
call "%~dp0gradlew.bat" %*
set "EXITCODE=%ERRORLEVEL%"
endlocal & exit /b %EXITCODE%
