@echo off
setlocal
pushd "%~dp0.." || exit /b 1
if not exist "src/training/train_mobilenet_pytorch.py" exit /b 2
python -m venv .venv || exit /b 1
.venv\Scripts\python.exe -m pip install -r requirements.txt || exit /b 1
.venv\Scripts\python.exe -m pip check || exit /b 1
popd
exit /b 0
