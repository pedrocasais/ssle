for s in registry ingestion storage analytics sensor prometheus attacker; do
  docker tag ssle-$s:1.1 10.255.255.245:5000/ssle-$s:1.1
  docker push 10.255.255.245:5000/ssle-$s:1.1
done
curl http://10.255.255.245:5000/v2/_catalog
