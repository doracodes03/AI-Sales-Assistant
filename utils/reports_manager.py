import json
import os
from datetime import datetime

REPORTS_FILE = "reports.json"

def save_report(company, product, pitch, metrics, impact):
    """Saves a generated report to the local JSON file."""
    report = {
        "timestamp": datetime.now().isoformat(),
        "company": company,
        "product": product,
        "pitch": pitch,
        "metrics": metrics,
        "impact": impact
    }
    
    with open(REPORTS_FILE, "a") as f:
        f.write(json.dumps(report) + "\n")

def load_reports():
    """Loads all saved reports from the local JSON file."""
    reports = []
    if os.path.exists(REPORTS_FILE):
        with open(REPORTS_FILE, "r") as f:
            for line in f:
                if line.strip():
                    reports.append(json.loads(line))
    return reports
