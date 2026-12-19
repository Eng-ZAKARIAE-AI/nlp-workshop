
cd "C:\chemin\vers\le\projet"
py -3.13 -m venv .venv

# Autoriser l’activation uniquement dans ce terminal
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
