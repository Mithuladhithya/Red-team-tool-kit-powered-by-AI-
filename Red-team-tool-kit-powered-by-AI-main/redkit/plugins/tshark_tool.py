import subprocess
import shlex
import platform

class Tool:
    def __init__(self):
        self.name = "Tshark Packet Capture"
        self.description = "Capture packets from a network interface."
        self.requires_root = True
        self.target_type = 'none'
        self.requires_target = False
        self.install_instructions = "Install Tshark (part of Wireshark): sudo apt-get update && sudo apt-get install tshark"

    def run(self, mode, args, config, logger, console):
        """Execute the tshark tool."""
        system = platform.system()
        install_instructions = self.install_instructions
        if system == "Windows":
            install_instructions = "Download and install Wireshark for Windows from https://www.wireshark.org/download.html and ensure tshark.exe is in your PATH."

        # Default interface and packet count
        interface = config.get('tshark', {}).get('interface', 'eth0' if system != 'Windows' else 'Ethernet')
        count = config.get('tshark', {}).get('count', 100)

        # Allow overriding via args
        if '-i' in args:
            interface = args[args.index('-i') + 1]
        if '-c' in args:
            count = int(args[args.index('-c') + 1])

        command = f"tshark -i {shlex.quote(interface)} -c {count}"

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
                    logger.info(f"Tshark capture completed successfully on interface {interface}")
                else:
                    logger.warning(f"Tshark capture on {interface} finished with return code {process.returncode}")

            except FileNotFoundError:
                console.print("[bold red]Error: 'tshark' command not found.[/bold red]")
                console.print(f"Please install it: {install_instructions}")
                logger.error("'tshark' command not found.")
            except subprocess.TimeoutExpired:
                console.print("[bold red]Error: The Tshark capture timed out after 5 minutes.[/bold red]")
                logger.error("Tshark capture timed out.")
            except Exception as e:
                console.print(f"[bold red]An error occurred: {e}[/bold red]")
                logger.error(f"An exception occurred during tshark capture: {e}", exc_info=True)

        elif mode == 'config':
            console.print(f"Current tshark config: {config.get('tshark', {})}")
            console.print("To configure, edit ~/.redkit/config.yml under 'tools.tshark_packet_capture'.")
