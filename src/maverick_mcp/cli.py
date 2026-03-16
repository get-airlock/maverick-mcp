"""CLI entry point for maverick-mcp.

Usage:
    maverick serve          # Start MCP server (stdio mode)
    maverick serve --port 8300  # Start MCP server (SSE mode)
    maverick assess         # Run assessment interactively
    maverick profile        # Show current profile
    maverick reset          # Clear saved profile

Every Goose needs its Maverick.
"""

from __future__ import annotations

import argparse
import json
import sys

from .assessment import QUESTIONS, score_assessment
from .server import PROFILE_PATH, _load_profile


def cmd_serve(args: argparse.Namespace) -> None:
    """Start the MCP server."""
    # TODO: Wire up actual MCP server protocol (stdio or SSE)
    # For now, print a placeholder
    print("Maverick MCP server starting...")
    print(f"Mode: {'SSE on port ' + str(args.port) if args.port else 'stdio'}")
    print("Every Goose needs its Maverick.")
    print()
    print("TODO: Wire up mcp library server loop")
    # When implemented:
    # from mcp.server import Server
    # server = Server("maverick")
    # register tools from server.TOOLS
    # server.run()


def cmd_assess(_args: argparse.Namespace) -> None:
    """Run the behavioral assessment interactively in the terminal."""
    print("Let me get to know how you work.\n")
    print("10 quick questions — pick A or B, whichever feels more natural.\n")

    answers: dict[int, str] = {}

    for q in QUESTIONS:
        print(f"Q{q.id}: {q.text}")
        print(f"  A) {q.choice_a}")
        print(f"  B) {q.choice_b}")

        while True:
            choice = input("  > ").strip().lower()
            if choice in ("a", "b"):
                answers[q.id] = choice
                break
            print("  Pick A or B.")
        print()

    profile = score_assessment(answers)
    print(f"You're a {profile.name}.")
    print(f"{profile.style}")
    print(f"Role: {profile.role.value}")
    print(f"Population: {profile.population_pct}%")
    print()
    print(f"Adaptation: {profile.adaptation.prompt_injection}")


def cmd_profile(_args: argparse.Namespace) -> None:
    """Show the current saved profile."""
    saved = _load_profile()
    if saved is None:
        print("No profile saved. Run `maverick assess` first.")
        return

    print(f"Profile: {saved['profile_name']}")
    print(f"Role: {saved['role']}")
    print(f"Drives: D:{saved['drives']['dominance']} E:{saved['drives']['extraversion']} "
          f"C:{saved['drives']['patience']} F:{saved['drives']['formality']}")


def cmd_reset(_args: argparse.Namespace) -> None:
    """Clear saved profile."""
    if PROFILE_PATH.exists():
        PROFILE_PATH.unlink()
        print("Profile cleared.")
    else:
        print("No profile to clear.")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="maverick",
        description="Every Goose needs its Maverick. Behavioral intelligence for AI agents.",
    )
    sub = parser.add_subparsers(dest="command")

    serve_p = sub.add_parser("serve", help="Start MCP server")
    serve_p.add_argument("--port", type=int, default=None, help="SSE port (default: stdio)")

    sub.add_parser("assess", help="Run behavioral assessment")
    sub.add_parser("profile", help="Show current profile")
    sub.add_parser("reset", help="Clear saved profile")

    args = parser.parse_args()

    commands = {
        "serve": cmd_serve,
        "assess": cmd_assess,
        "profile": cmd_profile,
        "reset": cmd_reset,
    }

    handler = commands.get(args.command)
    if handler is None:
        parser.print_help()
        sys.exit(1)

    handler(args)


if __name__ == "__main__":
    main()
