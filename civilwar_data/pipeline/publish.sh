#!/bin/bash
# Assemble the GitHub Pages repo from the local work dir. Usage: publish.sh <work_dir> <repo_dir>
set -e
# Run resolve.py, classify.py and clean.py in <work> first (PIPELINE.md steps 5-5d).
W=$1; R=$2; D=$R/civilwar_data; M=$D/dyer_compendium
mkdir -p $D/pipeline $M/merged
mkdir -p $D/curation; cp -R $W/curation/. $D/curation/
cp $W/pipeline/{classify.py,clean.py,SPEC.md,chunk.py,extract_workflow.js,resolve.py,geocode.py,build_master.py,companies.py,prep_site.py,prep_detail.py,prep_structure.py,prep_browse.py,DETAIL_DATA.md,spot_sample.py,spot_workflow.js,classify_batches.py,classify_workflow.js,dedupe_candidates.py,dedupe_workflow.js,sources.json,data_dictionary.md,publish.sh,verify_sample.py,apply_round.py,PIPELINE.md,STRUCTURE_DESIGN.md,structure.py,structure_common.py,structure_army.py,structure_lineage.py,structure_attach.py,structure_commanders.py,structure_events.py,structure_csa.py,structure_navy.py,attach_condense.py,site_norm.py} $D/pipeline/
cp $W/geocache.json $D/pipeline/geocache.json
cp $W/pipeline/PIPELINE.md $D/PIPELINE.md; cp $W/pipeline/PIPELINE.md $M/PIPELINE.md
python3 -I $W/pipeline/build_master.py $W $M $W/pipeline/sources.json > /dev/null
python3 -I $W/pipeline/companies.py $M/csv > /dev/null  # unit_companies.csv (csv only, not in dyer.sqlite)
gzip -9 -c $M/dyer.sqlite > $M/dyer.sqlite.gz && rm $M/dyer.sqlite
for f in $W/merged/*.json; do b=$(basename $f); [ $M/merged/$b.gz -nt $f ] || gzip -9 -c $f > $M/merged/$b.gz; done
python3 -I $W/pipeline/prep_site.py $M/csv $R/civilwar_v3
python3 -I $W/pipeline/prep_detail.py $M/csv $R/civilwar_v3
python3 -I $W/pipeline/prep_structure.py $W/structure $M/csv $R/civilwar_v3
python3 -I $W/pipeline/prep_browse.py $M/csv $W/structure $R/civilwar_v3
