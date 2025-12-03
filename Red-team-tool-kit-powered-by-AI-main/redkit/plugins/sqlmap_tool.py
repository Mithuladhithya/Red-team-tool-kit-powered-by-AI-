import subprocess
import shlex
import platform

class Tool:
    def __init__(self):
        self.name = "SQLMap"
        self.description = "Detect and exploit SQL injection vulnerabilities."
        self.requires_root = False
        self.target_type = 'url'
        self.requires_target = True  # Let the CLI know this tool needs a target
        self.install_instructions = "Install sqlmap: sudo apt-get update && sudo apt-get install sqlmap"

    def run(self, mode, args, config, logger, console):
        """Execute the sqlmap tool."""
        if not args:
            console.print("[red]Target URL is required.[/red]")
            return
        target_url = args[0]

        # Platform-specific adjustments
        system = platform.system()
        install_instructions = self.install_instructions
        command_name = "sqlmap"
        if system == "Windows":
            install_instructions = "Install sqlmap for Windows (e.g., `pip install sqlmap`) and ensure it is in your PATH."
            # If installed via pip, sqlmap might need to be run as `sqlmap.py`
            # We will try `sqlmap` first.

        # Default to a safe, non-intrusive check using --batch for non-interactive use
        sqlmap_args = config.get('default_args', '--batch --level=1 --risk=1')
        command = f"{command_name} -u {shlex.quote(target_url)} {sqlmap_args}"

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

                if process.stdout:
                    for line in iter(process.stdout.readline, ''):
                        console.print(line, end='')
                        logger.info(line.strip())
                
                process.wait()

                logger.info(f"SQLMap scan completed for {target_url} with return code {process.returncode}")

            except FileNotFoundError:
                console.print(f"[bold red]Error: '{command_name}' command not found.[/bold red]")
                console.print(f"Please install it: {install_instructions}")
                logger.error(f"'{command_name}' command not found.")
            except subprocess.TimeoutExpired:
                console.print("[bold red]Error: The SQLMap scan timed out after 5 minutes.[/bold red]")
                logger.error("SQLMap scan timed out.")
            except Exception as e:
                console.print(f"[bold red]An error occurred: {e}[/bold red]")
                logger.error(f"An exception occurred during sqlmap scan: {e}", exc_info=True)

        elif mode == 'config':
            console.print(f"Current sqlmap config: {config}")
            console.print("To configure, edit ~/.redkit/config.yml under 'tools.sqlmap'.")
