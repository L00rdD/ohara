# Ohara: Python with Pillow (covers), 7-Zip and bsdtar (to turn .cbr into .cbz), and
# su-exec, to start as root only long enough to hand the library to PUID:PGID
FROM python:3.13-alpine
RUN apk add --no-cache 7zip libarchive-tools su-exec && pip install --no-cache-dir pillow https://github.com/L00rdD/franky/archive/refs/tags/v0.1.0.tar.gz
WORKDIR /app
COPY entrypoint.sh /entrypoint.sh
COPY *.py ./
COPY web ./web
ENV PUID=1000 PGID=1000
EXPOSE 8585
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
  CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:%s/api/ping' % os.environ.get('OHARA_PORT', '8585'), timeout=4)"
ENTRYPOINT ["/entrypoint.sh"]
CMD ["python", "-u", "ohara.py"]
