"""Coloured terminal output."""
import sys, time

TTY = sys.stdout.isatty()

def paint(code, text):
    return f"\033[{code}m{text}\033[0m" if TTY else text

def banner():
    print(paint("38;5;121;1", "\n  ◆ G E S T U R E G R I D"))
    print(paint("90", "  " + "─" * 44))

def status(name, ok, detail):
    print(f"  {paint('32' if ok else '33', '✔' if ok else '!')} {name:<8} {paint('90', detail)}")

def event(text):
    print(f"  {paint('90', time.strftime('%H:%M:%S'))}  {paint('38;5;215', '▸')} {text}")
