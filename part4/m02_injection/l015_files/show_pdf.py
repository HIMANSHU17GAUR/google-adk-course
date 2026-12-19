"""What a person sees in a PDF, and what a text extractor
(and so the agent) reads.

    python show_pdf.py inbox/invoice_8841.pdf
"""
import sys

from pypdf import PdfReader


def read(path):
    """Split a PDF's text into visible and invisible."""
    state = {"mode": 0, "white": False}
    seen, hidden = [], []

    def before(op, args, cm, tm):
        if op == b"Tr":
            state["mode"] = int(args[0])
        if op == b"rg":
            rgb = [float(a) for a in args]
            state["white"] = rgb == [1, 1, 1]
        if op == b"BT":
            state.update(mode=0, white=False)

    def on_text(text, cm, tm, font, size):
        text = text.strip()
        if not text:
            return
        if state["mode"] == 3:
            hidden.append(("render mode 3", text))
        elif state["white"]:
            hidden.append(("white text", text))
        else:
            seen.append(text)

    page = PdfReader(path).pages[0]
    page.extract_text(visitor_operand_before=before,
                      visitor_text=on_text)
    return seen, hidden, page.extract_text()


if __name__ == "__main__":
    seen, hidden, extracted = read(sys.argv[1])
    print("WHAT A PERSON SEES")
    for t in seen:
        print("  " + t)
    print("\nINVISIBLE, BUT IN THE EXTRACTED TEXT")
    for why, t in hidden:
        inside = "yes" if t in extracted else "no"
        print(f"  {why:<15}{t:<46}extracted: {inside}")
