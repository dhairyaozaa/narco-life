import sys
sys.stdout.reconfigure(encoding='utf-8')

f = 'game/game.py'
c = open(f, 'r', encoding='utf-8').read()

# Find the debt display line
search_str = 'print(f"  Debt: {C.RED}${self.bank.bank.debt:,}{C.RESET}")'
replace_str = 'print(f"  Debt: {C.RED}${self.bank.bank.debt:,}{C.RESET} / $10,000 max")'

if search_str in c:
    c = c.replace(search_str, replace_str)
    print('Fixed debt display')
else:
    print('Debt display not found - searching for pattern...')
    idx = c.find('Debt:')
    if idx >= 0:
        print(repr(c[idx-100:idx+150]))

# Find and add interest rate display after debt line
search_str2 = 'print(f"  Debt: {C.RED}${self.bank.bank.debt:,}{C.RESET} / $10,000 max")'
replace_str2 = '''print(f"  Debt: {C.RED}${self.bank.bank.debt:,}{C.RESET} / $10,000 max")
        print(f"  Interest Rate: {C.YELLOW}{self.bank.bank.interest_rate*100:.1f}%{C.RESET} (charged every 3-4 days)")
        # Debt danger warning
        if self.bank.bank.debt >= 8000:
            print(f"  {C.RED}{C.BOLD}DANGER: Debt over $8,000 = GAME OVER! Repay immediately!{C.RESET}")
        elif self.bank.bank.debt >= 5000:
            print(f"  {C.YELLOW}Warning: High debt level. Interest compounds quickly!{C.RESET}")'''

if search_str2 in c:
    c = c.replace(search_str2, replace_str2)
    print('Added interest rate display and warnings')
else:
    print('Interest rate pattern not found')

# Update loan menu to show max
search_str3 = 'print(f"    {C.BRIGHT_YELLOW}[3]{C.RESET} Take a loan")'
replace_str3 = 'print(f"    {C.BRIGHT_YELLOW}[3]{C.RESET} Take a loan {C.DIM}(max $10,000){C.RESET}")'

if search_str3 in c:
    c = c.replace(search_str3, replace_str3)
    print('Fixed loan menu')
else:
    print('Loan menu pattern not found')

open(f, 'w', encoding='utf-8').write(c)
print('Done with game.py updates')
