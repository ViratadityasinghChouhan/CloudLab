FROM alpine:3.20

RUN apk add --no-cache bash git python3 py3-yaml iproute2 \
    && adduser -D -s /bin/bash cadet

COPY cloudlab-tool /usr/local/bin/cloudlab-tool
RUN chmod 755 /usr/local/bin/cloudlab-tool

# Provision Mission 01 (Save the Linux City - Sector 7) base scenario
RUN mkdir -p /home/cadet/linux_city/sector7 /home/cadet/linux_city/logs \
    && printf "=== LINUX CITY SECTOR 7 EMERGENCY LOG ===\nSTATUS: CRITICAL POWER LOSS\nHINT: A hidden override code is stored in this folder.\nUse 'ls -la' to reveal hidden dotfiles, then inspect with 'cat'.\n" > /home/cadet/linux_city/sector7/distress.log \
    && printf "CLOUDLAB-SECTOR7-ONLINE\n" > /home/cadet/linux_city/sector7/.override_code \
    && printf "Telemetry offline. Waiting for beacon_ack.txt and restored/ directory.\n" > /home/cadet/linux_city/logs/system.err \
    && chown -R cadet:cadet /home/cadet \
    && chmod 644 /home/cadet/linux_city/sector7/distress.log /home/cadet/linux_city/sector7/.override_code

USER cadet
WORKDIR /home/cadet
CMD ["sleep", "1800"]
