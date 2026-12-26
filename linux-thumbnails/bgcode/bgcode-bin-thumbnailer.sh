#!/bin/bash
# generate thumbnail from bgcode file using the bgcode binary from prusa3d/libbgcode:
# convert bgcode to ascii gcode, then extract the embedded thumbnail from it

set -euo pipefail

if (($# < 2)); then
  echo "$0: input_file_name output_file_name [size]" >&2
  exit 1
fi

INPUT_FILE=$1
OUTPUT_FILE=$2
SIZE=${3:-0}

BGCODE=$(command -v bgcode || true)
BGCODE=${BGCODE:-$HOME/.local/bin/bgcode}

TEMP=$(mktemp --directory --tmpdir tumbler-bgcode-XXXXXX)
trap 'rm -rf "$TEMP"' EXIT

cp "$INPUT_FILE" "$TEMP/source.bgcode"
"$BGCODE" "$TEMP/source.bgcode" >&2
gcode-with-thumbnail-thumbnailer.py "$TEMP/source.gcode" "$OUTPUT_FILE" "$SIZE"
