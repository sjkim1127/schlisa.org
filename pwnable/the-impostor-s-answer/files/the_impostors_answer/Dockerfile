# Local copy of the "The Impostor's Answer" service.  The program runs with exactly the libraries shipped
# next to this file, whichever libc the base image carries.
FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends socat && rm -rf /var/lib/apt/lists/* \
    && useradd -m -u 1000 ctf
COPY s7online /usr/local/bin/s7online
COPY libc.so.6 ld-linux-x86-64.so.2 /opt/lib/
COPY flag.txt /opt/s7/flag.txt
RUN chmod 755 /usr/local/bin/s7online && chown root:ctf /opt/s7/* && chmod 640 /opt/s7/*
USER ctf
EXPOSE 1102
CMD ["socat", "-T", "300", "TCP-LISTEN:1102,reuseaddr,fork,max-children=64", "EXEC:/opt/lib/ld-linux-x86-64.so.2 --library-path /opt/lib /usr/local/bin/s7online,stderr"]
