
FROM nginx:latest
COPY app/ /usr/share/nginx/html/
 
RUN printf '%s\n' \
  'server {' \
  '  listen 80;' \
  '  server_name _;' \
  '  root /usr/share/nginx/html;' \
  '  index index.html;' \
  '  location / { try_files $uri $uri/ =404; }' \
  '  location = /healthz { access_log off; default_type text/plain; return 200 "ok\n"; }' \
  '}' > /etc/nginx/conf.d/default.conf

  EXPOSE 80
 
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD wget -q -O /dev/null