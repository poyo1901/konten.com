---
name: bedah-brief
description: Pembaca brief. Pakai saat pengguna menempel detail campaign, syarat, do and dont, atau link folder materi.
---

1. Buat `campaign/NAMA/brief.md` dari `campaign/_contoh/brief.md`. Salin nama produk dan narasi wajib persis; tandai salah ketik di brief, jangan ikut disalin.
2. Unduh materi ke `campaign/NAMA/materi/`. Folder Google Drive bisa dibaca lewat konektor Drive.
3. Untuk tiap video jalankan `python3 alat/klip.py lembar VIDEO` (40 detik per lembar, lanjutkan dengan `--dari 40`), lalu **lihat gambarnya**.
4. Catat di brief.md: detik yang bagus, detik produk dengan kemasan terbaca, dan detik yang harus dihindari:
   - produk merek lain yang sejenis atau iklan merek lain
   - teks bawaan yang berisi klaim, atau yang akan bertabrakan dengan teks kita
   - momen yang mempermalukan orang di video
5. Catat adegan mana yang benar-benar satu kejadian. Itu menentukan apa yang boleh diklaim naskah.
