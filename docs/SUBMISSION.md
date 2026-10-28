# Laporan Praktikum CI/CD

Nama: Farrel Ardya Ghalyndra
NIM: 101012330102
Kelas: TT-47-10
URL repository: https://github.com/arelardya/python-crud-api
Tanggal pengujian: 28 Oktober 2026 (WIB)

## Status dan bukti

Implementasi dan pengujian end-to-end telah berhasil.

- [x] Tugas A: repository privat GitHub dan Pipeline dari SCM; build #1 dan #2 sukses.
- [x] Tugas B: push ke main memicu build #2 tanpa Build Now; push delivery HTTP 200.
- [x] Tugas C: dua pesan sebelum build #2 tetap tersedia setelah container diganti.
- [x] Tugas D: test otomatis, Docker HEALTHCHECK, dan tag commit SHA terverifikasi.
- [x] Screenshot Jenkins sukses: evidence/jenkins-build-2.png.
- [x] Console Output lengkap: evidence/jenkins-build-2-console.txt.
- [x] Screenshot webhook sukses: evidence/github-push-200.png.
- [x] Curl health, CRUD, dan validasi: evidence/curl-crud.txt.
- [x] Persistensi: evidence/before.json, evidence/after.json, dan identitas container.
- [x] Kegagalan setup nyata dan perbaikannya dijelaskan di bawah.

### Jejak pengujian otomatis

- Commit: a242e2a41ffb63e9ac180d6b9bcf70acea9bade6.
- Push delivery: 4e5d9c62-d29e-11f1-818a-e8c6a71dd15d.
- Waktu delivery: 28 Oktober 2026, 14:07:59 WIB; respons HTTP 200.
- Build Jenkins #2: dimulai sekitar 14:08:05 WIB; SUCCESS.
- Penyebab build: "Started by GitHub push by arelardya".
- Seluruh stage checkout, syntax, 10 test, build image, deploy, dan health check lolos.
- API: http://localhost:5001; Jenkins: http://localhost:8082.
- Dua pesan dibuat pukul 14:07:49 WIB dan masih tersedia sesudah deployment #2.
- Container sebelum: a0483cd5e649f2e14517251b75d8377afb390711cf55daa60cc24b531d0a7ca7.
- Container sesudah: e69f69cc4daef2e8a6836bf4e1a3a386001a059786c2c48b11dfb0dd5a877bc2.
- Volume: production-api-data, mount /var/lib/backend_data.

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

Hasil CRUD dan persistensi melalui deployment Jenkins #2 telah tersimpan di evidence/.

Contoh masalah yang telah dicegah pada implementasi: localhost di dalam Jenkins
menunjuk ke container Jenkins sendiri. Implementasi memakai network bersama dan
hostname production-api-container. Jangan mengklaim ini sebagai kegagalan build
aktual kecuali error tersebut memang terjadi pada pengujian Anda.
