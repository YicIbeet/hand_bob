@echo off
rem Build this project without touching %USERPROFILE%\.gradle (needed inside the
rem agent sandbox, which can only write inside the workspace).
rem Uses the already-extracted Gradle distribution and a project-local Gradle home.
setlocal
set "JAVA_HOME=C:\Users\Ibeet\.jdks\temurin-21"
set "PATH=%JAVA_HOME%\bin;%PATH%"
set "GRADLE_DIST=%USERPROFILE%\.gradle\wrapper\dists\gradle-8.14.2-bin\2pb3mgt1p815evrl3weanttgr\gradle-8.14.2\bin\gradle.bat"
if not exist "%GRADLE_DIST%" (
    echo [build-offline] cached Gradle distribution not found:
    echo   %GRADLE_DIST%
    exit /b 1
)
call "%GRADLE_DIST%" %* --offline -g "%~dp0..\.gradle-home"
exit /b %ERRORLEVEL%
