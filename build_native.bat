@echo off
cmake -S . -B builds\windows -DCMAKE_BUILD_TYPE=Release
cmake --build builds\windows --config Release
