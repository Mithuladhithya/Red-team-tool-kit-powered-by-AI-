import subprocess
import shlex
import os
import xml.etree.ElementTree as ET

class Tool:
    def __init__(self):
        self.name = "Metasploit Framework"
        self.description = "Automatically run Metasploit scanner modules based on Nmap results."
        self.requires_root = False
        self.target_type = 'none' # The tool gets its target from the nmap file
        self.install_instructions = "Install Metasploit: https://www.metasploit.com/"

        # Mapping of services found by Nmap to Metasploit modules
        self.service_module_map = {
            'ftp': 'auxiliary/scanner/ftp/anonymous',
            'ssh': 'auxiliary/scanner/ssh/ssh_version',
            'telnet': 'auxiliary/scanner/telnet/telnet_version',
            'http': 'auxiliary/scanner/http/http_version',
            'https': 'auxiliary/scanner/http/http_version',
            'microsoft-ds': 'auxiliary/scanner/smb/smb_version',
            'netbios-ssn': 'auxiliary/scanner/smb/smb_version',
        }

    def run(self, mode, args, config, logger, console):
        """Run Metasploit scanner modules based on Nmap XML output."""
        if not args:
            console.print("[red]Nmap XML file path is required.[/red]")
            return
        
        nmap_xml_path = args[0]

        if not os.path.exists(nmap_xml_path):
            console.print(f"[red]Nmap XML file not found at: {nmap_xml_path}[/red]")
            return

        console.print(f"[cyan]Analyzing Nmap results from {nmap_xml_path}...[/cyan]")

        try:
            tree = ET.parse(nmap_xml_path)
            root = tree.getroot()
        except ET.ParseError as e:
            console.print(f"[red]Error parsing Nmap XML file: {e}[/red]")
            logger.error(f"Nmap XML parse error: {e}")
            return

        host_node = root.find('host')
        if host_node is None:
            console.print("[yellow]No host information found in Nmap XML.[/yellow]")
            return

        target_ip = host_node.find('address').get('addr')
        if not target_ip:
            console.print("[yellow]Could not determine target IP from Nmap XML.[/yellow]")
            return

        ports_node = host_node.find('ports')
        if ports_node is None:
            console.print("[yellow]No open ports found in Nmap XML.[/yellow]")
            return

        for port_node in ports_node.findall('port'):
            state_node = port_node.find('state')
            if state_node is None or state_node.get('state') != 'open':
                continue

            service_node = port_node.find('service')
            if service_node is not None:
                service_name = service_node.get('name', '').lower()
                
                if service_name in self.service_module_map:
                    module = self.service_module_map[service_name]
                    console.print(f"[green]Service '{service_name}' found. Running Metasploit module: {module}[/green]")
                    
                    # Construct the msfconsole command
                    msf_command = f"use {module}; set RHOSTS {target_ip}; run; exit"
                    command = f"msfconsole -q -x \"{msf_command}\""

                    logger.info(f"Executing Metasploit command: {command}")
                    try:
                        process = subprocess.Popen(
                            command,
                            shell=True, # msfconsole command needs shell
                            stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT,
                            text=True,
                            bufsize=1,
                            universal_newlines=True
                        )

                        console.print(f"[bold]Output for {module}:[/bold]")
                        if process.stdout:
                            for line in iter(process.stdout.readline, ''):
                                console.print(line, end='')
                                logger.info(line.strip())
                        
                        process.wait()

                    except Exception as e:
                        console.print(f"[red]An error occurred while running Metasploit module {module}: {e}[/red]")
                        logger.error(f"Metasploit execution error: {e}", exc_info=True)
