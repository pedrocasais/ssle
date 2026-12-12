#/usr/bin/sh

mkdir -p out/1

printf "1\ns 1 /root/out/1/email.eml\nq\n" | mail

munpack -f /root/out/1/email.eml -C /root/out/1

cd out/1

tar -xvf software.tar.gz

chmod +x payload.elf


