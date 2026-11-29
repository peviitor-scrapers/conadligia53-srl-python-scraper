"""Scraper for CONADLIGIA53 S.R.L. (CIF 41360953) jobs published on ANOFM."""
import json
import sys
import urllib.request
from datetime import date, datetime, timezone

CIF = "41360953"
COMPANY = "CONADLIGIA53 S.R.L."
API_URL = "https://mediere.anofm.ro/api/entity/vw_public_job_posting?rowCount=100&employer_tax_code=41360953"
JOB_URL = "https://mediere.anofm.ro/app/module/mediere/job/"
UPLOAD_URL = "https://api.peviitor.ro/v1/scraper/jobs/upload/"
USER_AGENT = "conadligia53-srl-python-scraper"

# ANOFM writes localities in capitals, without diacritics -> correct spelling
LOCALITY_FIXES = {
    'TARGU JIU': 'Târgu Jiu',
    'IASI': 'Iași',
}

# ANOFM work_regime_id -> peviitor workmode ("remote", "on-site", "hybrid")
WORKMODE_BY_REGIME = {
    1: "on-site",  # Sediu
    2: "remote",   # La domiciliu
    3: "remote",   # Telemuncă
    4: "hybrid",   # Hibrid - sediu + telemuncă
    5: "hybrid",   # Hibrid - sediu + la domiciliu
    6: "remote",   # Hibrid - telemuncă + la domiciliu (no office days)
}

def fetch_anofm_jobs():
    """Download the company's jobs from ANOFM."""
    response = urllib.request.urlopen(API_URL, timeout=60).read()
    return json.loads(response)['rows']

def clean_location(raw_location):
    """'Gorj > MUNICIPIUL TARGU JIU > TARGU JIU' -> 'Târgu Jiu'"""
    locality = raw_location.split(' > ')[-1].strip()
    if locality.startswith('BUCURESTI'):
        return 'București'
    return LOCALITY_FIXES.get(locality, locality.title())

def convert_workmode(work_regime_id):
    """ANOFM work regime -> peviitor workmode, or None if the value is unknown."""
    return WORKMODE_BY_REGIME.get(work_regime_id)


def is_valid(anofm_job, today=None):
    """Keep only active jobs that belong to our company."""
    today = today or date.today()
    if anofm_job["employer_tax_code"] != CIF:
        return False
    expiry = anofm_job.get("job_expiry_date")
    if expiry and date.fromisoformat(expiry) < today:
        return False
    return True

def build_job(anofm_job):
    """Convert one ANOFM job into the peviitor format."""
    job = {
        'url': JOB_URL + str(anofm_job['id']),
        'title': anofm_job['occupation'],
        'company': COMPANY,
        'cif': CIF,
        'location': [clean_location(anofm_job['address_locality_name'])],
        'date': datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        'status':'scraped',
    }
    
    workmode = convert_workmode(anofm_job['work_regime_id'])
    if workmode:
        job['workmode'] = workmode
    
    return job



def upload(jobs):
    """Send the jobs to peviitor and return the API's answer."""
    body = json.dumps(jobs, ensure_ascii=False).encode('utf-8')
    request = urllib.request.Request(
        UPLOAD_URL,
        data=body,
        method='POST',
        headers={'Content-type':'application/json', 'User-Agent': USER_AGENT},
    )
    
    return urllib.request.urlopen(request, timeout=60).read().decode('utf-8')



def main():
    peviitor_jobs = []
    skipped = 0

    for anofm_job in fetch_anofm_jobs():
        if is_valid(anofm_job):
            peviitor_jobs.append(build_job(anofm_job))
        else:
            skipped += 1
            
            
    print("Valid:", len(peviitor_jobs), "| Skipped:", skipped)
    print(json.dumps(peviitor_jobs, indent=2, ensure_ascii=False))

    if "--upload" in sys.argv:
        if peviitor_jobs:
            print("Uploading...")
            print(upload(peviitor_jobs))
        else:
            print("No valid jobs - nothing to upload.")
    else:
        print("DRY RUN - nothing was sent. Run with --upload to send the jobs.")
        
if __name__ == "__main__":
    main()