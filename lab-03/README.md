# Lab 03 - Desktop security applications

This lab provides PyQt5 desktop clients for Caesar, RSA, and ECC. Caesar calls the existing Lab 2 API. The Lab 3 Flask API provides RSA and ECC operations.

## Install dependencies (PowerShell)

From this folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If `py` is unavailable, use your installed Python 3 executable.

## Caesar

Run `python api.py` from `lab-02` in one terminal, then `python caesar_cipher.py` from `lab-03` in another. The client uses `http://127.0.0.1:5000/api/caesar`.

## RSA and ECC

Start the Lab 3 API with `python api.py` in one terminal, then start `python rsa_cipher.py` or `python ecc_cipher.py` in another. The API listens on `127.0.0.1:5000` by default; set `LAB03_PORT` to choose a different port and `LAB03_API_URL` in the client terminal to match it.

The `.ui` files are the editable Qt Designer sources; the clients use the generated Python files in `ui/`. After editing a form, regenerate its Python file from this folder, for example: `pyuic5 -x ./ui/caesar.ui -o ./ui/caesar.py` (repeat for `rsa` and `ecc`). RSA and ECC keys are saved under their respective `cipher/*/keys` folders and ignored by Git. These apps are coursework demonstrations, not production cryptography.
