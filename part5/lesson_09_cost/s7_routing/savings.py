"""How much do we save when easy questions go to Flash-Lite?

Here an easy question costs as much as an average one. Really
it often costs less, and then we save less.

python savings.py
"""

from compare import thousand
from router import FLASH, LITE

AGAIN = 0.10  # of 100 easy ones, 10 are asked again with Flash


def mixed(easy):
    """US dollars for 1,000 questions; easy is a share."""
    hard = 1 - easy + easy * AGAIN
    return easy * thousand(LITE) + hard * thousand(FLASH)


def main():
    print("1,000 questions, calculated from measured tokens")
    print("easy ones    dollars   saved")
    for easy in (0, 0.3, 0.5, 0.7, 0.9):
        price = mixed(easy)
        saved = 1 - price / thousand(FLASH)
        print(f"{easy:>9.0%}{price:>11.2f}{saved:>8.0%}")


if __name__ == "__main__":
    main()
