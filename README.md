# TataSurya Adaptif

Aplikasi belajar IPA (Tata Surya) dengan Decision Tree. Flask + SQLite.

## Jalankan lokal
    pip install -r requirements.txt
    python app.py

## Push ke GitHub
    git init
    git add .
    git commit -m "TataSurya Adaptif"
    git branch -M main
    git remote add origin https://github.com/USERNAME/tatasurya-adaptif.git
    git push -u origin main

## Opsi A - Render
1. render.com -> New -> Web Service -> pilih repo ini.
2. Build: `pip install -r requirements.txt`  Start: `gunicorn app:app`
   (atau pilih Blueprint, otomatis dari render.yaml; SECRET_KEY dibuat otomatis).
3. PENTING: di paket gratis, siswa.db hilang tiap restart/deploy.
   Pakai Persistent Disk (berbayar), mount ke /data, lalu set env `DB_PATH=/data/siswa.db`.

## Opsi B - PythonAnywhere (SQLite permanen)
1. Di Bash console:
       git clone https://github.com/USERNAME/tatasurya-adaptif.git
       cd tatasurya-adaptif
       python3 -m venv venv && source venv/bin/activate
       pip install -r requirements.txt
2. Tab Web -> Add a new web app -> Manual configuration -> pilih versi Python yang sama dengan venv.
3. Isi Virtualenv: /home/USERNAME/tatasurya-adaptif/venv
4. Edit file WSGI, ganti isinya:
       import sys, os
       sys.path.insert(0, "/home/USERNAME/tatasurya-adaptif")
       os.environ["SECRET_KEY"] = "ISI-STRING-ACAK-PANJANG"
       from app import app as application
5. Klik Reload. Update berikutnya: `git pull` lalu Reload.

Catatan: siswa.db sengaja tidak di-commit (berisi data siswa).
