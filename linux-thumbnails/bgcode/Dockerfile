# syntax=docker/dockerfile:1
# Static bgcode CLI from prusa3d/libbgcode, see ../Taskfile.yml (task bgcode:build)
ARG ALPINE_VERSION=3.21
FROM alpine:${ALPINE_VERSION} AS build
RUN apk add --no-cache bash build-base cmake git linux-headers
COPY build.sh /usr/local/bin/build-bgcode.sh
ARG LIBBGCODE_REF
RUN build-bgcode.sh "${LIBBGCODE_REF}" /out/bgcode -DCMAKE_EXE_LINKER_FLAGS=-static

FROM scratch
ARG TARGETOS
ARG TARGETARCH
ARG TARGETVARIANT
COPY --from=build /out/bgcode /bgcode-${TARGETOS}-${TARGETARCH}${TARGETVARIANT}
