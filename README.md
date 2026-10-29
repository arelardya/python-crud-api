# Python CRUD API

REST API Python dengan pipeline CI/CD menggunakan Jenkins, GitHub, Docker, dan ngrok.
Data pesan disimpan pada Docker named volume `production-api-data`.

## Menjalankan aplikasi

```sh
docker build -t python-crud-api:manual .
docker network inspect jenkins-net >/dev/null 2>&1 || docker network create jenkins-net
docker volume create production-api-data
docker run -d --name production-api-container --network jenkins-net \
  -p 127.0.0.1:5001:5000 \
  -v production-api-data:/var/lib/backend_data python-crud-api:manual
curl -i http://localhost:5001/health
```

## Endpoint

| Method | Endpoint | Fungsi |
| --- | --- | --- |
| GET | `/health` | Memeriksa status aplikasi |
| GET | `/messages` | Menampilkan daftar pesan |
| POST | `/messages` | Menambahkan pesan |
| DELETE | `/messages?index=0` | Menghapus pesan berdasarkan index |

Contoh menambahkan pesan:

```sh
curl -i -X POST http://localhost:5001/messages \
  -H 'Content-Type: application/json' \
  -d '{"message":"Pesan pertama"}'
```

Pesan harus berupa string yang tidak kosong dan maksimal 500 karakter.

## Struktur proyek

- `app.py`: kode aplikasi REST API.
- `tests/test_api.py`: pengujian otomatis untuk aplikasi.
- `Dockerfile`: image aplikasi dan HEALTHCHECK.
- `Jenkinsfile`: seluruh tahap pipeline, termasuk deployment langsung.
- `compose.yaml` dan `infra/Dockerfile.jenkins`: konfigurasi Jenkins di Docker.

## Pengujian

```sh
python3 -m unittest discover -s tests -v
```

## Jenkins

```sh
docker network inspect jenkins-net >/dev/null 2>&1 || docker network create jenkins-net
docker compose up -d --build
```

Jenkins tersedia pada `http://localhost:8082`. Job menggunakan `Jenkinsfile`
dari branch `main` dengan credential checkout `github-pat-readonly`.
Push GitHub memicu pipeline melalui ngrok dan endpoint `/github-webhook/`.
Webhook menggunakan secret terpisah untuk memverifikasi signature SHA-256.

Pipeline menjalankan checkout, pemeriksaan sintaks, test, build image,
deployment, dan health check. Image diberi tag nomor build dan commit SHA.
Container baru memakai named volume yang sama agar data tetap tersimpan.

Konfigurasi Docker socket pada Jenkins ditujukan untuk lab pribadi.
Token, password, dan webhook secret disimpan di luar source code.
