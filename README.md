# conadligia53-srl-python-scraper

Scraper for the jobs of **CONADLIGIA53 S.R.L.** (CIF 41360953, Târgu Jiu), published on the
[ANOFM job portal](https://mediere.anofm.ro). Jobs are sent to [peviitor.ro](https://peviitor.ro).

## How it works
1. Downloads the company's jobs from the public ANOFM API, filtered by CIF.
2. Keeps only active jobs (not expired) that belong to this CIF.
3. Converts them to the peviitor format: locality only, with diacritics; workmode from the ANOFM work regime.
4. Prints the jobs (dry run). Sends them only when run with `--upload`.

## Run
```
python scraper.py            # dry run - nothing is sent
python scraper.py --upload   # send the jobs to peviitor
```

## Tests
```
python -m unittest discover -s tests -v
```

No external dependencies - Python 3 standard library only.