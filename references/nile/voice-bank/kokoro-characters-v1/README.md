# Bank suara karakter Kokoro — versi 1

Tanggal: 2 Desember 2026. Pemilik alur: Nile.

## Pilihan yang mendasari bank ini

Pengguna memilih **“Tetap Kokoro saja”** setelah diberi pilihan antara VO Indonesia dengan mesin lain atau audisi stok Inggris dengan Kokoro. Karena itu paket ini berisi **sampel sintetis bahasa Inggris dan profil stok yang dapat dipakai ulang**. Tidak ada kloning manusia, tidak ada rekaman orang dari media sosial yang diambil, dan tidak ada penggantian narasi Indonesia pada sepuluh naskah BMC.

Kokoro lokal mendukung jalur bahasa Inggris Amerika/Inggris Britania, Spanyol, Prancis, Hindi, Italia, Portugis Brasil, Jepang dan Mandarin. Bahasa Indonesia tidak tercantum pada daftar bahasa runtime yang diperiksa. Tuner referensi eksperimentalnya khusus Inggris dan bertujuan mendekatkan kemiripan, bukan menjamin suara identik. Tuner tetap nonaktif dan bobot tuner tidak diunduh.

## Delapan profil

Deskripsi di bawah merupakan **arahan casting**, bukan hasil penilaian dengar. Nama profil adalah label fiksi; bukan identitas pengisi suara manusia.

| Profil | Suara stok | Kecepatan | Arah casting |
|---|---|---|---|
| narator_hangat | af_heart | 0,98 | Narator akrab dan jelas |
| narator_tegas | am_michael | 0,98 | Narator informatif dan tenang |
| wanita_ceria | af_bella | 1,02 | Rani, Sari, Tia, Nina, Mira; arah responsif |
| wanita_santai | af_sky | 0,98 | Naya dan tokoh suasana tenang |
| wanita_dewasa | af_jessica | 0,96 | Ibu; arah lebih tenang |
| pria_santai | am_fenrir | 1,00 | Dimas, Bimo, Adit; arah percakapan |
| pria_ringan | am_liam | 1,00 | Tamu, teman dan adik dewasa; arah reaksi ringan |
| pria_dewasa | am_adam | 0,96 | Ayah; arah lebih tenang |

Kecepatan hanya mengatur durasi relatif. Ia bukan pengendali emosi atau umur. Karakter perlu diuji melalui kalimat, tanda baca, jeda dan pilihan take. Peta semua sepuluh naskah ada di `casting-bmc.json`; penetapan suara masih provisional sampai audisi didengarkan. Peran anak/kakak/adik di peta ini diusulkan sebagai anggota keluarga dewasa.

## Sampel dan cara membandingkan

- `samples/<profil>.wav`: audio mono 24 kHz untuk referensi dan penyuntingan, tanpa musik/efek.
- `samples/<profil>.json`: teks yang benar-benar dikirim, suara/kecepatan, waktu kata, durasi, hash audio dan identitas permintaan.
- `profiles.json`: sumber pengaturan untuk pemakaian ulang.
- `generation-receipts.json`: bukti pembuatan/pemakaian ulang take.
- `audition-index.json`: urutan dan waktu mulai tiap suara pada berkas audisi gabungan, setelah berkas tersebut dibuat.
- `verification.json`: hasil pemeriksaan teknis yang benar-benar dijalankan.

Semua delapan profil mengucapkan kalimat Inggris yang sama agar perbandingan tidak bergantung pada isi berbeda. Kalimat tersebut merupakan teks audisi baru, bukan petikan ucapan orang lain. Sampel tidak diberi musik agar suara dapat dinilai dengan jelas.

Periksa sendiri kejernihan, karakter suara, pengucapan, reaksi dan kenyamanan mendengar. **Pemeriksaan dengar manusia belum dilakukan oleh Nile.** Pemeriksaan decode, amplitudo dan waktu kata tidak membuktikan kualitas akting atau kemiripan dengan seseorang.

## Pemakaian ulang pada komputer Nile

Jalankan dari workspace Nile. Dependensi yang dipakai adalah runtime Kokoro dan adapter yang sudah terpasang; paket ini tidak memasang model atau membuka layanan baru.

```bash
python3 voice-bank/kokoro-characters-v1/speak.py --list
```

Untuk kalimat Inggris baru, simpan teks dalam berkas, lalu pilih profil:

```bash
python3 voice-bank/kokoro-characters-v1/speak.py \
  --profile pria_santai --language en \
  --project path/to/project --input-file path/to/line-en.txt
```

Program mengambil suara dan kecepatan dari registry, memeriksa hash aset, lalu memakai adapter Kokoro yang sama dengan alur Nile. Take lengkap yang identik dapat dipakai ulang dari cache yang diverifikasi. Teks, pengaturan, model atau aset yang berbeda menghasilkan identitas permintaan berbeda. Jangan memakai timing lama untuk audio baru.

Bahasa harus dinyatakan. Permintaan `--language id` ditolak sebelum sintesis. Ini mencegah teks Indonesia otomatis diproses seolah-olah Inggris. Penanda bahasa tidak dapat memeriksa kebenaran bahasa isi teks; pemanggil tetap harus memasukkan kalimat Inggris.

## Jika nanti memakai rekaman referensi

MP3/WAV milik pengguna atau pengisi suara dengan izin yang jelas dapat dipersiapkan sebagai referensi terpisah. Untuk tuner Kokoro yang ditinjau: satu pembicara, 3–30 detik, maksimal 10 MB, 8–96 kHz, tanpa musik/lapisan suara. Hasilnya tetap penyesuaian kemiripan berbahasa Inggris. Periksa izin, model/ketentuan dan hasil audisi sebelum mengaktifkan atau menyimpan pack.

Sampel stok dalam paket ini sudah berbentuk WAV yang dapat diperiksa, tetapi **tidak ditandai sebagai pack kloning hasil enrollment**. Tidak ada bobot `.pt` hasil tuning yang dibuat. Batas format yang sesuai tidak berarti kemiripan suara atau kesiapan tuner sudah terbukti.

## Bukti sumber dan batas lisensi

Runtime sumber dipin ke `remsky/Kokoro-FastAPI` commit `f2a5270d2ccd9590bc87e2393c774814f23fe7a1`. Deklarasi lisensi model/wrapper yang dicatat adalah Apache-2.0; catatan per aset dan hash ada di `provenance.json` dan `profiles.json`. Tidak ada klaim audit independen atas seluruh data pelatihan atau hak identitas setiap pembicara di data asal.

Sumber teknis lokal: `tools/kokoro-fastapi/docs/inno-tune.md`, validator bahasa runtime, manifest instalasi dan `KOKORO_VOICE_WORKFLOW.md`. Bank ini tidak mengubah konfigurasi layanan, bobot model, film yang sudah selesai, atau naskah BMC berbahasa Indonesia.

## Penempatan paket

Untuk memakai CLI pada komputer Nile, simpan folder hasil ekstrak di `voice-bank/kokoro-characters-v1/` di bawah workspace Nile. ZIP bukan aplikasi mandiri: ia menggunakan `scripts/kokoro_narration.py`, bobot stok serta runtime lokal yang sudah dipasang. Cache produksi dan bobot model tidak dibagikan dalam paket ini.
