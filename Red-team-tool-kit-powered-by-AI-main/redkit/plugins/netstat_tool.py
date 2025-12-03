import subprocess
import shlex
import platform

class Tool:
    def __init__(self):
        self.name = "Netstat"
        self.description = "Display network connections."
        self.requires_root = False
        self.target_type = 'none'
        self.requires_target = False
        self.install_instructions = "Netstat is usually pre-installed on most operating systems."

    def run(self, mode, args, config, logger, console):
        """Execute the netstat tool."""
        system = platform.system()
        if system == "Windows":
            command = "netstat -an"
        else:
            command = "netstat -tuln"

        if mode == 'dry-run':
            console.print(f"[cyan]Command:[/cyan] {command}")
            return

        if mode == 'run':
            logger.info(f"Executing command: {command}")
            console.print(f"Running command: {command}")
            try:
                process = subprocess.run(
                    shlex.split(command),
                    capture_output=True,
                    text=True,
                    timeout=60  # 1-minute timeout
                )

                console.print(process.stdout)
                if process.stderr:
                    console.print("[yellow]Stderr:[/yellow]")
                    console.print(process.stderr)

                if process.returncode == 0:
                    logger.info(f"Netstat command completed successfully.")
                else:
                    logger.warning(f"Netstat command finished with return code {process.returncode}")
                    logger.warning(f"Stderr: {process.stderr}")

            except FileNotFoundError:
                console.print("[bold red]Error: 'netstat' command not found.[/bold red]")
                console.print(f"Please ensure it is installed and in your PATH.")
                logger.error("'netstat' command not found.")
            except subprocess.TimeoutExpired:
                console.print("[bold red]Error: The netstat command timed out after 1 minute.[/bold red]")
                logger.error("Netstat command timed out.")
            except Exception as e:
                console.print(f"[bold red]An error occurred: {e}[/bold red]")
                logger.error(f"An exception occurred during netstat command: {e}", exc_info=True)

        elif mode == 'config':
            console.print(f"Current netstat config: {config}")
            console.print("This tool has no specific configuration options in config.yml.")
