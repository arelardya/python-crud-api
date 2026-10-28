# Laporan Praktikum CI/CD - Draft

Nama: Farrel Ardya
NIM / kelas: [isi]
URL repository: https://github.com/arelardya/python-crud-api
Tanggal verifikasi lokal/Docker: 28 Oktober 2026 (WIB); Jenkins/webhook: belum diuji

## Status dan bukti

Implementasi tersedia. Jangan menandai pengujian Jenkins, webhook, Docker, atau volume
berhasil sebelum benar-benar dijalankan dan bukti aktual dilampirkan.

- [ ] Tugas A: repository GitHub dan Jenkins Pipeline dari SCM, semua stage sukses.
- [ ] Tugas B: push ke main memicu build tanpa Build Now; push delivery webhook sukses.
- [ ] Tugas C: minimal dua pesan tetap ada sesudah container diganti oleh Jenkins.
- [x] Tugas D: kode test otomatis, Docker HEALTHCHECK, dan tag commit SHA tersedia.
- [ ] Tugas D: eksekusi fitur tambahan terverifikasi di Docker/Jenkins.
- [ ] Screenshot Jenkins job dan nomor build sukses.
- [ ] Console Output: checkout, syntax, tests, image build, deploy, health.
- [ ] Screenshot webhook push delivery sukses, dengan data sensitif disembunyikan.
- [ ] Output curl health, POST, GET, DELETE, dan validasi input.
- [ ] JSON before/after, nomor build dan identitas container sebelum/sesudah redeploy.
- [ ] Satu kegagalan nyata dan langkah perbaikannya dicatat.

Simpan bukti lokal di `evidence/`. Direktori ini diabaikan Git untuk menghindari publikasi
log atau screenshot sensitif secara tidak sengaja. Lampirkan bukti yang sudah diperiksa
melalui kanal pengumpulan tugas yang diminta dosen.

## Pengembangan (Tugas D)

1. **Test otomatis:** menggunakan Python unittest agar tidak memerlukan dependency
   tambahan. Test memeriksa endpoint health, CRUD, POST tidak valid, batas 500 karakter,
   DELETE tidak valid, penulisan bersamaan, serta persistensi saat server dimulai ulang.
   Test restart lokal tidak menggantikan bukti persistensi named volume Docker.
2. **Docker HEALTHCHECK:** Docker memeriksa endpoint dari dalam container secara berkala.
   Jenkins menunggu status healthy lalu menjalankan curl dari container Jenkins ke API.
   Dengan demikian status proses internal dan konektivitas antarkontainer diperiksa.
3. **Tag commit SHA:** setiap image diberi tag BUILD_NUMBER dan sha-<commit>, sehingga
   image dapat ditelusuri ke revisi kode. Tag latest hanya diperbarui setelah health check.

## Jawaban pertanyaan analisis

### 1. Urutan dari git push hingga container baru berjalan

Developer melakukan commit lalu push ke main. GitHub mengirim event push melalui
HTTPS ngrok ke endpoint `/github-webhook/` Jenkins. Trigger GitHub memeriksa SCM dan
menjadwalkan build ketika ada revisi baru. Jenkins checkout repository memakai credential
read-only, memvalidasi sintaks, menjalankan test, dan membangun image Docker. Pipeline
mengganti container aplikasi sambil memasang named volume yang sama. Docker health
check dan curl dari Jenkins memverifikasi layanan sebelum build dinyatakan sukses.

### 2. Perbedaan PAT, webhook secret, dan ngrok authtoken

PAT mengautentikasi Jenkins ke GitHub untuk membaca repository melalui HTTPS.
Webhook secret dipakai untuk memverifikasi tanda tangan payload webhook, sehingga
penerima dapat memeriksa bahwa event dikirim oleh pihak yang mengetahui secret.
ngrok authtoken menghubungkan agent ngrok ke akun ngrok agar tunnel dapat dijalankan.
Ketiganya memiliki fungsi berbeda dan tidak saling menggantikan.

### 3. Mengapa PAT read-only cukup untuk checkout tetapi tidak untuk push?

Checkout hanya membaca objek dan file repository. Contents: Read-only menyediakan
akses tersebut. Push mengubah isi repository dan memerlukan izin tulis yang tidak
diberikan pada token ini. Git client developer menggunakan autentikasi terpisah untuk push.

### 4. Risiko Docker socket pada Jenkins

Akses ke socket memungkinkan Jenkins mengendalikan Docker Engine host, termasuk
membuat container dengan mount filesystem host dan hak istimewa tinggi. Kode pipeline
yang tidak dipercaya dapat menyalahgunakan akses tersebut. Konfigurasi ini hanya untuk
lab pribadi; produksi membutuhkan pembatasan akses dan agent yang terisolasi.

### 5. Mengapa perubahan URL ngrok memutus webhook?

GitHub menyimpan Payload URL tertentu. Jika URL tunnel berubah, GitHub masih mengirim
event ke alamat lama yang mungkin tidak aktif. Payload URL harus diperbarui ke URL
HTTPS tunnel yang sedang berjalan, dengan path `/github-webhook/` yang benar.

### 6. Mengapa named volume bertahan setelah container dihapus?

Writable layer container dihapus bersama container, sedangkan named volume dikelola
Docker sebagai objek terpisah. File messages.json berada di volume production-api-data
yang dipasang ke `/var/lib/backend_data`. Container baru membaca file yang sama jika
memasang volume tersebut. Penghapusan volume secara eksplisit tetap menghapus data.

### 7. Perbedaan CI dan CD dalam pipeline

CI mencakup pengambilan kode, validasi sintaks, test otomatis, dan build image untuk
memeriksa integrasi perubahan. CD pada lab ini melakukan deployment otomatis ke
container yang berjalan dan memverifikasi kesehatannya setelah perubahan lolos CI.

### 8. Jika deploy sukses tetapi health check gagal

Build tetap harus dianggap gagal. Periksa log container, status Docker HEALTHCHECK,
port, network, path data, dan konfigurasi aplikasi. Perbaiki penyebab lalu jalankan build
baru, atau redeploy image dari build sukses sebelumnya dengan volume yang sama.
Pipeline ini tidak melakukan rollback otomatis. Jangan menghapus volume sebagai
langkah perbaikan umum karena data tugas dapat hilang.

## Kegagalan nyata dan perbaikan

Kegagalan setup yang benar-benar terjadi sebelum build Jenkins pertama:

- Gejala: Docker Compose menolak network jenkins-net karena label Compose tidak cocok.
- Tahap: startup infrastruktur, belum ada nomor build Jenkins.
- Penyebab: script deployment API sudah membuat network tersebut di luar Compose.
- Perbaikan: network ditandai external di compose.yaml; start-jenkins.sh membuatnya
  hanya bila belum ada, sehingga API dan Jenkins memakai network yang sama.
- Pengujian ulang: container jenkins-server berhasil berjalan; Docker CLI di Jenkins
  berhasil terhubung ke Docker Engine. Lihat evidence/verification.md.

Hasil CRUD dan persistensi manual sudah tersimpan. Bukti persistensi melalui Jenkins
masih harus ditambahkan setelah credential dan build Jenkins berfungsi.

Contoh masalah yang telah dicegah pada implementasi: localhost di dalam Jenkins
menunjuk ke container Jenkins sendiri. Implementasi memakai network bersama dan
hostname production-api-container. Jangan mengklaim ini sebagai kegagalan build
aktual kecuali error tersebut memang terjadi pada pengujian Anda.
