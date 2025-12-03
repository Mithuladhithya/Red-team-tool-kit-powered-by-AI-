import subprocess
import shlex
import platform
from ai_models import risk_analyzer
from rich.table import Table

class Tool:
    def __init__(self):
        self.name = "WhatWeb Scan"
        self.description = "Identify technologies used on a website."
        self.requires_root = False
        self.target_type = 'url'
        self.requires_target = True
        self.install_instructions = "Install whatweb: sudo apt-get update && sudo apt-get install whatweb"

    def run(self, mode, args, config, logger, console):
        """Execute the whatweb tool."""
        if not args:
            console.print("[red]Target URL is required.[/red]")
            return
        target = args[0]

        system = platform.system()
        install_instructions = self.install_instructions
        if system == "Windows":
            install_instructions = "WhatWeb is not officially supported on Windows. You can try running it under WSL (Windows Subsystem for Linux)."

        command = f"whatweb {shlex.quote(target)}"

        if mode == 'dry-run':
            console.print(f"[cyan]Command:[/cyan] {command}")
            return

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

                output_lines = []
                if process.stdout:
                    for line in iter(process.stdout.readline, ''):
                        console.print(line, end='')
                        logger.info(line.strip())
                        output_lines.append(line)
                
                process.wait()

                if process.returncode == 0:
                    logger.info(f"WhatWeb scan completed successfully for target {target}")
                    # AI-powered analysis
                    console.print("\n[bold cyan]AI Risk Analysis:[/bold cyan]")
                    table = Table(show_header=True, header_style="bold magenta")
                    table.add_column("Technology")
                    table.add_column("Risk Level")

                    # WhatWeb output can have multiple lines, but the main summary is on one line
                    for line in output_lines:
                        if target in line and '[' in line: # This is a heuristic to find the line with technologies
                            try:
                                technologies = line.split('[', 1)[1].rsplit(']', 1)[0]
                                for tech in technologies.split(','):
                                    tech = tech.strip()
                                    risk = risk_analyzer.analyze_technology(tech)
                                    table.add_row(tech, risk)
                            except IndexError:
                                # Handle cases where the line doesn't have the expected format
                                pass
                    
                    console.print(table)
                else:
                    logger.warning(f"WhatWeb scan for {target} finished with return code {process.returncode}")

            except FileNotFoundError:
                console.print("[bold red]Error: 'whatweb' command not found.[/bold red]")
                console.print(f"Please install it: {install_instructions}")
                logger.error("'whatweb' command not found.")
            except subprocess.TimeoutExpired:
                console.print("[bold red]Error: The WhatWeb scan timed out after 5 minutes.[/bold red]")
                logger.error("WhatWeb scan timed out.")
            except Exception as e:
                console.print(f"[bold red]An error occurred: {e}[/bold red]")
                logger.error(f"An exception occurred during whatweb scan: {e}", exc_info=True)

        elif mode == 'config':
            console.print(f"Current whatweb config: {config}")
            console.print("To configure, edit ~/.redkit/config.yml under 'tools.whatweb_scan'.")
