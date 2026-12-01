"""Entry point for Speed Rush."""

from core.game import Game


def main():
    """Create and run the Speed Rush application."""
    app = Game()
    app.run()


if __name__ == "__main__":
    main()
