@echo off
echo [EspremeRB] Verificando dependencias...
pip install pyinstaller customtkinter tkinterdnd2 --quiet

echo [EspremeRB] Limpando cache antigo...
if exist build rmdir /s /q build
if exist dist  rmdir /s /q dist

echo [EspremeRB] Buildando .exe...
pyinstaller --onefile --windowed --name EspremeRB --clean --noconfirm ^
  --icon EspremeRB.ico ^
  --collect-data magika ^
  --add-data "C:\Users\rapab\AppData\Local\Programs\Python\Python312\Lib\site-packages\customtkinter;customtkinter" ^
  --add-data "C:\Users\rapab\AppData\Local\Programs\Python\Python312\Lib\site-packages\tkinterdnd2;tkinterdnd2" ^
  espremerb.py

echo.
if exist dist\EspremeRB.exe (
    echo [OK] Pronto: dist\EspremeRB.exe
) else (
    echo [ERRO] Build falhou. Veja saida acima.
)
pause
