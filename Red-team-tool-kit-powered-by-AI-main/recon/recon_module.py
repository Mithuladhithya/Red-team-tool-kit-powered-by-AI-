# recon/recon_module.py
import os

def run_nmap(target):
    print(f"[+] Running Nmap scan on {target}")
    os.system(f"nmap -sV -p- {target} -oN reporting/nmap_report.txt")

def whois_lookup(target):
    print(f"[+] Performing WHOIS lookup on {target}")
    os.system(f"whois {target} > reporting/whois_report.txt")
