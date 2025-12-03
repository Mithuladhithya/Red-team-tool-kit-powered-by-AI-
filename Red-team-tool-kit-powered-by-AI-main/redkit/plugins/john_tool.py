import subprocess
import shlex
import platform

class Tool:
    def __init__(self):
        self.name = "John the Ripper"
        self.description = "Run John the Ripper on a hash file."
        self.requires_root = False
        self.target_type = 'file'
        self.requires_target = True
        self.install_instructions = "Install John the Ripper: sudo apt-get update && sudo apt-get install john"

    def run(self, mode, args, config, logger, console):
        """Execute the john tool."""
        if not args:
            console.print("[red]Hash file path is required.[/red]")
            return
        hash_file = args[0]

        system = platform.system()
        install_instructions = self.install_instructions
        if system == "Windows":
            install_instructions = "Download and install John the Ripper for Windows from https://www.openwall.com/john/ and ensure it is in your PATH."

        wordlist = config.get('default_wordlist', '/usr/share/wordlists/rockyou.txt')
        if '--wordlist' in args:
            wordlist = args[args.index('--wordlist') + 1]

        command = f"john --wordlist={wordlist} {shlex.quote(hash_file)}"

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
                    logger.info(f"John the Ripper run completed successfully for file {hash_file}")
                    # To show cracked passwords, the user should run `john --show <hash_file>`
                    console.print("\n[bold cyan]Run `john --show` to see cracked passwords.[/bold cyan]")
                else:
                    logger.warning(f"John the Ripper run for {hash_file} finished with return code {process.returncode}")

            except FileNotFoundError:
                console.print("[bold red]Error: 'john' command not found.[/bold red]")
                console.print(f"Please install it: {install_instructions}")
                logger.error("'john' command not found.")
            except subprocess.TimeoutExpired:
                console.print("[bold red]Error: The John the Ripper run timed out after 30 minutes.[/bold red]")
                logger.error("John the Ripper run timed out.")
            except Exception as e:
                console.print(f"[bold red]An error occurred: {e}[/bold red]")
                logger.error(f"An exception occurred during john run: {e}", exc_info=True)

        elif mode == 'config':
            console.print(f"Current john config: {config}")
            console.print("To configure, edit ~/.redkit/config.yml under 'tools.john_the_ripper'.")
