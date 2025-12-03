import subprocess
import shlex
import platform
from rich.table import Table

class Tool:
    def __init__(self):
        self.name = "Gobuster Scan"
        self.description = "Run a Gobuster scan on a target."
        self.requires_root = False
        self.target_type = 'url'
        self.requires_target = True
        self.install_instructions = "Install gobuster: sudo apt-get update && sudo apt-get install gobuster"

    def run(self, mode, args, config, logger, console):
        """Execute the gobuster tool."""
        if not args:
            console.print("[red]Target URL is required.[/red]")
            return
        target = args[0]

        system = platform.system()
        install_instructions = self.install_instructions
        if system == "Windows":
            install_instructions = "Download and install Gobuster for Windows from https://github.com/OJ/gobuster/releases and ensure it is in your PATH."

        wordlist = config.get('default_wordlist', '/usr/share/wordlists/dirb/common.txt')
        if '--wordlist' in args:
            wordlist = args[args.index('--wordlist') + 1]

        command = f"gobuster dir -u {shlex.quote(target)} -w {wordlist}"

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
                    logger.info(f"Gobuster scan completed successfully for target {target}")
                    console.print("\n[bold cyan]Scan Results:[/bold cyan]")
                    table = Table(show_header=True, header_style="bold magenta")
                    table.add_column("Path")
                    table.add_column("Status Code")

                    for line in output_lines:
                        if "Found:" in line:
                            parts = line.split()
                            path = parts[1]
                            status = parts[2].replace("(", "").replace(")", "")
                            table.add_row(path, status)
                    
                    console.print(table)
                else:
                    logger.warning(f"Gobuster scan for {target} finished with return code {process.returncode}")

            except FileNotFoundError:
                console.print("[bold red]Error: 'gobuster' command not found.[/bold red]")
                console.print(f"Please install it: {install_instructions}")
                logger.error("'gobuster' command not found.")
            except subprocess.TimeoutExpired:
                console.print("[bold red]Error: The Gobuster scan timed out after 10 minutes.[/bold red]")
                logger.error("Gobuster scan timed out.")
            except Exception as e:
                console.print(f"[bold red]An error occurred: {e}[/bold red]")
                logger.error(f"An exception occurred during gobuster scan: {e}", exc_info=True)

        elif mode == 'config':
            console.print(f"Current gobuster config: {config}")
            console.print("To configure, edit ~/.redkit/config.yml under 'tools.gobuster_scan'.")
