---
name: potong-klip
description: Editor video. Pakai untuk merakit rencana menjadi video vertikal atau memperbaiki adegan tertentu.
---

1. Cari titik potong tepat: `python3 alat/klip.py lembar VIDEO --dari 7 --lama 5 --fps 4`.
2. Rakit: `python3 alat/klip.py rakit campaign/NAMA/rencana-1.json`.
3. Lihat `hasil/lembar-draf-1-0.jpg` yang dibuat otomatis.

Perbaiki jika: teks menutupi wajah atau kemasan (ubah `y`), frame awal buram, orang lain muncul sekilas di awal adegan, atau adegan berakhir kosong. `durasi` lebih panjang dari `ambil` berarti gerak lambat.

Video keluar tanpa suara. Jangan pakai audio asli atau menempelkan lagu: musik dipilih di TikTok.
