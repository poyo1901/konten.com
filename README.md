# Kantor Klipper TikTok

Ruang kerja Claude Code untuk mengerjakan campaign clipping: memilih campaign, membedah brief, menulis naskah, memotong video, memeriksa, sampai menyiapkan posting.
Proyek pribadi, bukan aplikasi resmi Konten.com dan tidak terhubung ke akun Anda.

## Cara pakai

Buka folder ini di Claude Code, lalu tulis misalnya:

- `/kantor` lalu tempel brief dan link materi: dikerjakan sampai draf video jadi
- `/pilih-campaign` lalu tempel daftar campaign
- `/tulis-naskah buat versi kedua dengan hook berbeda`
- `/evaluasi` lalu tempel views klip yang sudah tayang

Alat potong butuh [ffmpeg](https://ffmpeg.org/) dan Pillow (`pip install pillow`).

## Pelacak

Buka `index.html` di browser untuk mencatat campaign, klip, dan estimasi pendapatan. Data hanya tersimpan di browser itu; gunakan **Unduh cadangan** dan **Pulihkan** untuk memindahkannya.

## Privasi

Repo ini publik. Brief, materi, video, dan data pendapatan sudah dikecualikan lewat `.gitignore`.
