#!/bin/sh
# usage: sparql.sh query.rq out.json
curl -s -m 280 -G https://query.wikidata.org/sparql -H 'Accept: application/sparql-results+json' -H 'User-Agent: ww2-explorer/0.1 (personal history site)' --data-urlencode "query@$1" -o "$2"
