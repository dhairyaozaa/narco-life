"""
NARCO LIFE — Terminal Trading RPG
Main entry point.
"""
import os
import sys

# Ensure game package is importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def enable_ansi_windows():
    """Enable ANSI escape codes on Windows 10+."""
    if os.name == 'nt':
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
        except Exception:
            # Try the newer API
            try:
                os.system('')  # This enables ANSI on newer Windows terminals
            except Exception:
                pass


def main():
    enable_ansi_windows()

    # Set console title
    os.system('title NARCO LIFE — Terminal Trading RPG')

    # Hide cursor
    sys.stdout.write("\033[?25l")

    try:
        from game.game import Game
        game = Game()
        game.run()
    except KeyboardInterrupt:
        print("\n\n  Goodbye, trader.")
    except Exception as e:
        # Restore cursor
        sys.stdout.write("\033[?25h")
        print(f"\n  Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Restore cursor
        sys.stdout.write("\033[?25h")


if __name__ == "__main__":
    main()
