# Kantor Klipper TikTok

Ruang kerja untuk membuat klip campaign Konten.com. Jawab dalam bahasa Indonesia yang sederhana.

## Tim (skill)

| Peran | Skill | Hasil |
|---|---|---|
| Kepala kantor | `kantor` | Menjalankan semua tahap |
| Pencari campaign | `pilih-campaign` | Daftar prioritas |
| Pembaca brief | `bedah-brief` | `brief.md`, materi |
| Penulis naskah | `tulis-naskah` | `rencana-N.json` |
| Editor | `potong-klip` | `hasil/draf-N.mp4` |
| Pemeriksa | `cek-klip` | Lolos atau daftar perbaikan |
| Admin posting | `siapkan-posting` | `posting-N.md` |
| Analis | `evaluasi` | `data/pelajaran.md` |

## Folder

- `campaign/NAMA/`: brief, `materi/`, rencana, `hasil/`. Mulai dari `campaign/_contoh/`.
- `alat/klip.py`: `lembar`, `cek`, `rakit`. Butuh ffmpeg dan Pillow.
- `index.html`: pelacak campaign dan pendapatan, datanya di browser pengguna.
- `data/`: cadangan pelacak dan catatan hasil.

## Aturan

- Brief campaign selalu menang atas kebiasaan kantor ini.
- Data yang belum terlihat ditulis "BELUM DICEK", jangan ditebak.
- Jangan meminta password, OTP, atau nomor rekening. Login dilakukan pengguna sendiri.
- Jangan memakai karya clipper lain, membeli views, atau membuat engagement palsu.
- Repo ini publik. `campaign/` (selain `_contoh`), `data/`, dan video tidak di-commit. Jangan paksa dengan `git add -f`. Di sesi cloud file itu hilang saat sesi berakhir, jadi kirim hasilnya ke pengguna.
