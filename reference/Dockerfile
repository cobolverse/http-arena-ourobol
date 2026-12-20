# The reference build: the same pot.cbl, compiled by GnuCOBOL 3.2.
# Every entry's answers are compared with this one's, byte for byte.
FROM ubuntu:26.04 AS build
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends gnucobol3 gcc libc6-dev \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /src
COPY pot.cbl .
RUN cobc -x -O2 -fstatic-call -o pot pot.cbl

FROM ubuntu:26.04
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends libcob4t64 \
 && rm -rf /var/lib/apt/lists/*
COPY --from=build /src/pot /pot
EXPOSE 8080
CMD ["/pot"]
