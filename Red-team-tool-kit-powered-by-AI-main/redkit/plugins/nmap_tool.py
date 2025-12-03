import subprocess
import shlex
import platform
from ai_models import risk_analyzer
from rich.table import Table

import os
import uuid

class Tool:
    def __init__(self):
        self.name = "Nmap Scan"
        self.description = "Run an Nmap scan on a target."
        self.requires_root = False
        self.target_type = 'ip'
        self.requires_target = True  # Let the CLI know this tool needs a target
        self.install_instructions = "Install nmap: sudo apt-get update && sudo apt-get install nmap"

    def run(self, mode, args, config, logger, console):
        """Execute the nmap tool and return the path to the XML output file."""
        if not args:
            console.print("[red]Target IP or hostname is required.[/red]")
            return None
        target = args[0]

        system = platform.system()
        install_instructions = self.install_instructions
        if system == "Windows":
            install_instructions = "Download and install Nmap for Windows from https://nmap.org/download.html and ensure it is in your PATH."

        ports = config.get('default_ports', '--top-ports 20')
        if '--ports' in args:
            ports = args[args.index('--ports') + 1]

        # Generate a unique filename for the XML output
        xml_output_path = os.path.join("reporting", f"nmap_scan_{uuid.uuid4()}.xml")

        command = f"nmap -sV {ports} -oX {xml_output_path} {shlex.quote(target)}"

        if mode == 'dry-run':
            console.print(f"[cyan]Command:[/cyan] {command}")
            return None

        if mode == 'run':
            logger.info(f"Executing command: {command}")
            console.print(f"Running command: {command}")
            try:
                process = subprocess.Popen(
                    shlex.split(command),
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1,
                    universal_newlines=True
                )

                if process.stdout:
                    for line in iter(process.stdout.readline, ''):
                        console.print(line, end='')
                        logger.info(line.strip())
                
                process.wait()

                if process.returncode == 0:
                    logger.info(f"Nmap scan completed successfully for target {target}")
                    console.print(f"[green]Nmap XML output saved to {xml_output_path}[/green]")
                    return xml_output_path # Return the path to the output file
                else:
                    logger.warning(f"Nmap scan for {target} finished with return code {process.returncode}")
                    return None

            except FileNotFoundError:
                console.print("[bold red]Error: 'nmap' command not found.[/bold red]")
                console.print(f"Please install it: {install_instructions}")
                logger.error("'nmap' command not found.")
                return None
            except subprocess.TimeoutExpired:
                console.print("[bold red]Error: The Nmap scan timed out after 10 minutes.[/bold red]")
                logger.error("Nmap scan timed out.")
                return None
            except Exception as e:
                console.print(f"[bold red]An error occurred: {e}[/bold red]")
                logger.error(f"An exception occurred during nmap scan: {e}", exc_info=True)
                return None

        elif mode == 'config':
            console.print(f"Current nmap config: {config}")
            console.print("To configure, edit ~/.redkit/config.yml under 'tools.nmap_scan'.")
        
        return None
