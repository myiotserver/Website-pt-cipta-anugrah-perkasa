# Website PT Cipta Anugrah Perkasa

Website company profile PT Cipta Anugrah Perkasa, termasuk katalog produk dalam format PDF.

## Deploy dengan Docker Compose

### Prasyarat

- Git
- Docker Engine dan Docker Compose plugin

### Jalankan website

Clone repository, lalu jalankan container:

```bash
git clone https://github.com/myiotserver/Website-pt-cipta-anugrah-perkasa.git
cd Website-pt-cipta-anugrah-perkasa
docker compose up -d --build
```

Jika repository diatur private, autentikasi GitHub terlebih dahulu dengan akun yang memiliki akses ke repository.

Website tersedia di [http://localhost:8080](http://localhost:8080). Compose memetakan port `8080` di host ke port `80` di container Nginx.

Untuk melihat log:

```bash
docker compose logs -f website
```

Untuk menghentikan website:

```bash
docker compose down
```

### Perbarui deployment

Setelah perubahan tersedia di branch `main`, jalankan:

```bash
git pull
docker compose up -d --build
```

Jika port `8080` sudah digunakan, ubah port di bagian `ports` pada `compose.yaml`, lalu jalankan kembali perintah deploy.

### Deploy di VPS

Jalankan langkah Docker Compose yang sama di VPS. Arahkan reverse proxy seperti Nginx atau Caddy ke port `8080`, lalu atur domain dan HTTPS pada reverse proxy tersebut. Pastikan firewall hanya membuka port yang diperlukan.

## Salin file statis ke folder web

Untuk menyalin file website ke folder yang disajikan web server lain, jalankan:

```bash
bash scripts/sync_public.sh
```

Secara default file disalin ke `~/Documents/Website-CAP-public`. Untuk memilih folder tujuan lain:

```bash
CAP_PUBLIC_DIR=/path/ke/folder-web bash scripts/sync_public.sh
```

Perintah ini membutuhkan `rsync`; folder tujuan harus disajikan oleh web server yang sudah dikonfigurasi.
