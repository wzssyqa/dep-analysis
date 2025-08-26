#!/bin/sh

wget https://popcon.debian.org/main/by_inst -O by_inst
wget https://ftp.debian.org/debian/dists/stable/main/binary-amd64/Packages.xz -O - | unxz > Packages
