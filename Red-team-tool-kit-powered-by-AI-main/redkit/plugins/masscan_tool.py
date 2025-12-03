import subprocess
import shlex
import platform
from rich.table import Table

class Tool:
    def __init__(self):
        self.name = "Masscan Scan"
        self.description = "Run a Masscan scan on a target."
        self.requires_root = True
        self.target_type = 'ip'
        self.requires_target = True
        self.install_instructions = "Install masscan: sudo apt-get update && sudo apt-get install masscan"

    def run(self, mode, args, config, logger, console):
        """Execute the masscan tool."""
        if not args:
            console.print("[red]Target IP or hostname is required.[/red]")
            return
        target = args[0]

        system = platform.system()
        install_instructions = self.install_instructions
        if system == "Windows":
            install_instructions = "Masscan is not officially supported on Windows. You may be able to build from source using a MinGW environment."

        ports = config.get('default_ports', '0-65535')
        if '--ports' in args:
            ports = args[args.index('--ports') + 1]

        rate = config.get('default_rate', '1000')
        if '--rate' in args:
            rate = args[args.index('--rate') + 1]

        command = f"masscan {shlex.quote(target)} -p{ports} --rate {rate}"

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
                    logger.info(f"Masscan scan completed successfully for target {target}")
                    console.print("\n[bold cyan]Scan Results:[/bold cyan]")
                    table = Table(show_header=True, header_style="bold magenta")
                    table.add_column("Port")
                    table.add_column("Protocol")
                    table.add_column("State")

                    for line in output_lines:
                        if "Discovered open port" in line:
                            parts = line.split()
                            port_protocol = parts[3].split('/')
                            port = port_protocol[0]
                            protocol = port_protocol[1]
                            state = parts[2]
                            table.add_row(port, protocol, state)
                    
                    console.print(table)
                else:
                    logger.warning(f"Masscan scan for {target} finished with return code {process.returncode}")

            except FileNotFoundError:
                console.print("[bold red]Error: 'masscan' command not found.[/bold red]")
                console.print(f"Please install it: {install_instructions}")
                logger.error("'masscan' command not found.")
            except subprocess.TimeoutExpired:
                console.print("[bold red]Error: The Masscan scan timed out after 10 minutes.[/bold red]")
                logger.error("Masscan scan timed out.")
            except Exception as e:
                console.print(f"[bold red]An error occurred: {e}[/bold red]")
                logger.error(f"An exception occurred during masscan scan: {e}", exc_info=True)

        elif mode == 'config':
            console.print(f"Current masscan config: {config}")
            console.print("To configure, edit ~/.redkit/config.yml under 'tools.masscan_scan'.")
