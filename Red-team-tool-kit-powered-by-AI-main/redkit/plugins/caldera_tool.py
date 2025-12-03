import json
import urllib.request
from rich.table import Table
import argparse # Added for parsing tool-specific arguments

class Tool:
    def __init__(self):
        self.name = "Caldera"
        self.description = "Interact with a MITRE Caldera server."
        self.requires_root = False
        self.target_type = 'none'
        self.requires_target = False

    def run(self, mode, args, config, logger, console):
        """Execute the caldera tool."""
        
        parser = argparse.ArgumentParser(description="Interact with a MITRE Caldera server.", prog="caldera_tool")
        parser.add_argument("--server-url", default=config.get('tools.caldera.url', 'http://localhost:8888'),
                            help="Caldera server URL (default: http://localhost:8888)")
        parser.add_argument("--api-key", default=config.get('tools.caldera.api_key', 'ADMIN123'),
                            help="Caldera API Key (default: ADMIN123)")

        subparsers = parser.add_subparsers(dest="subcommand", help="Caldera sub-commands")

        # Status sub-command
        status_parser = subparsers.add_parser("status", help="Check the status of the Caldera server.")

        # List Abilities sub-command
        list_abilities_parser = subparsers.add_parser("list-abilities", help="List all available abilities.")

        # List Adversaries sub-command
        list_adversaries_parser = subparsers.add_parser("list-adversaries", help="List all available adversaries.")

        # Run Operation sub-command
        run_operation_parser = subparsers.add_parser("run-operation", help="Start a new operation.")
        run_operation_parser.add_argument("--name", required=True, help="Name of the operation.")
        run_operation_parser.add_argument("--adversary", required=True, help="ID of the adversary to use.")

        # Parse arguments from the 'args' list passed by the CLI
        # If args is empty, argparse will try to parse sys.argv, which is not what we want.
        # So, we only parse if args is not empty.
        if not args:
            console.print("[red]Sub-command is required. Use --help for options.[/red]")
            return

        try:
            parsed_args = parser.parse_args(args)
        except SystemExit:
            # argparse exits on error, we want to catch it and return
            return

        caldera_url = parsed_args.server_url
        api_key = parsed_args.api_key

        if parsed_args.subcommand == 'status':
            self.get_status(caldera_url, api_key, logger, console)
        elif parsed_args.subcommand == 'list-abilities':
            self.list_abilities(caldera_url, api_key, logger, console)
        elif parsed_args.subcommand == 'list-adversaries':
            self.list_adversaries(caldera_url, api_key, logger, console)
        elif parsed_args.subcommand == 'run-operation':
            self.run_operation(caldera_url, api_key, logger, console, parsed_args.name, parsed_args.adversary)
        else:
            console.print(f"[red]Unknown sub-command or no sub-command provided. Use --help for options.[/red]")

    def _make_request(self, url, api_key, logger, method='GET', data=None):
        try:
            headers = {'KEY': api_key, 'Content-Type': 'application/json'}
            req = urllib.request.Request(url, headers=headers, method=method)
            if data:
                req.data = json.dumps(data).encode('utf-8')

            with urllib.request.urlopen(req, timeout=10) as response:
                if response.status in [200, 201]: # 201 for successful PUT
                    return json.loads(response.read().decode())
                else:
                    logger.warning(f"Error connecting to Caldera. Status code: {response.status}")
                    return None
        except urllib.error.URLError as e:
            logger.error(f"Error connecting to Caldera: {e.reason}")
            return None
        except Exception as e:
            logger.error(f"An exception occurred during Caldera request: {e}", exc_info=True)
            return None

    def get_status(self, caldera_url, api_key, logger, console):
        """Check the status of the Caldera server."""
        console.print(f"Connecting to Caldera at {caldera_url}...")
        data = self._make_request(f"{caldera_url}/api/rest", api_key, logger)
        if data:
            console.print("[green]Successfully connected to Caldera.[/green]")
            if isinstance(data, list) and any("abilities" in item.get("rel", "") for item in data):
                console.print("[green]Caldera API endpoint is responsive.[/green]")
            else:
                console.print("[yellow]Connected to the server, but the response does not look like the Caldera API.[/yellow]")
        else:
            console.print(f"[red]Error connecting to Caldera.[/red]")

    def list_abilities(self, caldera_url, api_key, logger, console):
        """List all available abilities in Caldera."""
        console.print("Fetching abilities from Caldera...")
        data = self._make_request(f"{caldera_url}/api/v2/abilities", api_key, logger)
        if data:
            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("ID")
            table.add_column("Name")
            table.add_column("Tactic")
            table.add_column("Technique ID")
            for ability in data:
                table.add_row(ability['ability_id'], ability['name'], ability['tactic'], ability['technique_id'])
            console.print(table)
        else:
            console.print("[red]Could not fetch abilities from Caldera.[/red]")

    def list_adversaries(self, caldera_url, api_key, logger, console):
        """List all available adversaries in Caldera."""
        console.print("Fetching adversaries from Caldera...")
        data = self._make_request(f"{caldera_url}/api/v2/adversaries", api_key, logger)
        if data:
            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("ID")
            table.add_column("Name")
            table.add_column("Description")
            for adversary in data:
                table.add_row(adversary['adversary_id'], adversary['name'], adversary['description'])
            console.print(table)
        else:
            console.print("[red]Could not fetch adversaries from Caldera.[/red]")

    def run_operation(self, caldera_url, api_key, logger, console, op_name, adversary_id):
        """Start a new operation in Caldera."""

        console.print(f"Starting operation '{op_name}' with adversary '{adversary_id}'...")

        data = {
            "index": "operations",
            "name": op_name,
            "adversary_id": adversary_id
        }

        response = self._make_request(f"{caldera_url}/api/rest", api_key, logger, method='PUT', data=data)

        if response:
            console.print("[green]Successfully started operation.[/green]")
            console.print(response)
        else:
            console.print("[red]Could not start operation.[/red]")
