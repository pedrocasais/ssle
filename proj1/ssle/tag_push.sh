for s in registry ingestion storage analytics sensor prometheus attacker; do
  docker tag ssle-$s:1.0 10.255.255.245:5000/ssle-$s:1.0
  docker push 10.255.255.245:5000/ssle-$s:1.0
done
curl http://10.255.255.245:5000/v2/_catalog
