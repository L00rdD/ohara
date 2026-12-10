#!/bin/sh
# Started as root (the default), Ohara gives the library's own folders to PUID:PGID
# when Docker made them for root (a library folder that did not exist yet), then runs
# as PUID:PGID; nothing else in the library is touched. Started as another user
# (`user:` in a compose file), it runs as that user, as it is.
set -e
if [ "$(id -u)" = 0 ]; then
  library="${OHARA_MANGA:-/manga}"
  mkdir -p "$library/.incoming" "$library/.ohara" 2>/dev/null || true
  for folder in "$library" "$library/.incoming" "$library/.ohara"; do
    if [ "$(stat -c %u "$folder" 2>/dev/null)" = 0 ]; then
      chown "$PUID:$PGID" "$folder" 2>/dev/null || echo "Installation: $folder belongs to root and cannot be given to $PUID:$PGID"
    fi
  done
  exec su-exec "$PUID:$PGID" "$@"
fi
exec "$@"
