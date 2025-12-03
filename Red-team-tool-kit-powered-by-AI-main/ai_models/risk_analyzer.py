# ai_models/risk_analyzer.py
import random

def analyze_service(service_name):
    risky_services = ["ftp", "telnet", "mysql", "rdp"]
    if any(rs in service_name.lower() for rs in risky_services):
        return "High Risk"
    return "Low Risk"

def analyze_technology(technology_name):
    risky_technologies = ["apache/2.2", "php/5.4", "iis/6.0", "wordpress", "joomla", "drupal"]
    if any(rt in technology_name.lower() for rt in risky_technologies):
        return "High Risk"
    
    cve_technologies = ["jquery", "bootstrap"]
    if any(ct in technology_name.lower() for ct in cve_technologies):
        return "Medium Risk (Check for CVEs)"
        
    return "Low Risk"