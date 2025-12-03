import logging
from rich.console import Console

logger = logging.getLogger(__name__)

class Tool:
    def __init__(self):
        self.name = "Echo Tool"
        self.description = "A simple tool that echoes its arguments."
        self.requires_target = False
        self.requires_root = False
        self.target_type = 'any'

    def run(self, mode: str, args: list, config: dict, logger: logging.Logger, console: Console):
        console.print(f"[bold green]Echo Tool running in {mode} mode.[/bold green]")
        console.print(f"Arguments received: {args}")
        console.print(f"Config received: {config}")
        logger.info(f"Echo Tool executed with args: {args}")
        return {"message": "Echo Tool executed successfully", "echoed_args": args}
