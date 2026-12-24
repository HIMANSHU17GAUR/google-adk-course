"""What happens if we cut the text after 400 characters?"""
from pathlib import Path

text = Path("documents/seaview.md").read_text()
flat = text.replace("\n", " ")
for cut in range(400, len(flat), 400):
    print("one piece ends:   ...", flat[cut - 40:cut])
    print("the next begins:  ", flat[cut:cut + 40], "...\n")
