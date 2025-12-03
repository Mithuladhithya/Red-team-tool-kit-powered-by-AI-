import subprocess
import shlex
import platform

class Tool:
    def __init__(self):
        self.name = "Nikto Scan"
        self.description = "Scan a web server for known vulnerabilities."
        self.requires_root = False
        self.target_type = 'url'
        self.requires_target = True  # Let the CLI know this tool needs a target
        self.install_instructions = "Install nikto: sudo apt-get update && sudo apt-get install nikto"

    def run(self, mode, args, config, logger, console):
        """Execute the nikto tool."""
        if not args:
            console.print("[red]Target host is required.[/red]")
            return
        target_host = args[0]

        # Platform-specific adjustments
        system = platform.system()
        command_name = "nikto"
        if system == "Windows":
            install_instructions = "Install Nikto for Windows (e.g., via Strawberry Perl) and ensure it's in your PATH."
            # Point directly to the downloaded script
            command_name = "perl C:\\Users\\mithu\\OneDrive\\Desktop\\nikto\\program\\nikto.pl"

        command = f"{command_name} -h {shlex.quote(target_host)}"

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

                if process.returncode == 0:
                    logger.info(f"Nikto scan completed successfully for {target_host}")
                else:
                    logger.warning(f"Nikto scan for {target_host} finished with return code {process.returncode}")

            except FileNotFoundError:
                console.print(f"[bold red]Error: '{command_name}' command not found.[/bold red]")
                console.print(f"Please install it: {install_instructions}")
                logger.error(f"'{command_name}' command not found.")
            except subprocess.TimeoutExpired:
                console.print("[bold red]Error: The command timed out after 5 minutes.[/bold red]")
                logger.error("Nikto scan timed out.")
            except Exception as e:
                console.print(f"[bold red]An error occurred: {e}[/bold red]")
                logger.error(f"An exception occurred during nikto scan: {e}", exc_info=True)

        elif mode == 'config':
            console.print(f"No configuration available for {self.name}.")
