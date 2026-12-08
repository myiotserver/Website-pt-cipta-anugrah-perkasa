FROM nginx:1.29-alpine

COPY index.html style.css brand.css products.css script.js favicon.ico site.webmanifest /usr/share/nginx/html/
COPY "assets/icons/Logo Company only.jpg" "Logo only.jpg" /usr/share/nginx/html/
COPY assets /usr/share/nginx/html/assets
COPY en /usr/share/nginx/html/en
COPY produk /usr/share/nginx/html/produk

EXPOSE 80
