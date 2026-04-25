import os
def pause():
    input("\nPress Enter to continue...")

def refresh():
    clear_screen()

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')