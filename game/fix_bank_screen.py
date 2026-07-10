"""Helper script to patch the bank screen in game.py"""

with open('game/game.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find and patch the bank screen around line 2460
new_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    new_lines.append(line)
    
    # After the Debt print line, insert the loan info display
    if 'self.bank.bank.debt' in line and 'Debt:' in line:
        indent = '        '
        new_lines.append(f'{indent}print(f"  Interest Rate: {{C.YELLOW}}{{self.bank.bank.interest_rate*100:.1f}}%/month{{C.RESET}} (rises with debt)")\n')
        new_lines.append(f'{indent}print(f"  Auto-payment: {{C.DIM}}+$50 every 3 days from wallet{{C.RESET}}")\n')
        new_lines.append(f'{indent}if self.bank.bank.debt >= 6000:\n')
        new_lines.append(f'{indent}    remaining = 8000 - self.bank.bank.debt\n')
        new_lines.append(f'{indent}    print(f"  {{C.RED}}{{C.BOLD}}WARNING: Bankruptcy at $8,000! (${{remaining:,}} left){{C.RESET}}")\n')
        new_lines.append(f'{indent}if self.bank.bank.debt > 0:\n')
        new_lines.append(f'{indent}    days_until = 3 - (self.player.day % 3)\n')
        new_lines.append(f'{indent}    print(f"  {{C.DIM}}Next payment in {{days_until}} day(s){{C.RESET}}")\n')
    
    i += 1

with open('game/game.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("Bank screen updated successfully!")
