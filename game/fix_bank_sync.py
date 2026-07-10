"""Helper script to sync bank_debt between player and bank systems"""

with open('game/game.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix 1: Sync bank_debt after taking a loan
old1 = '                self.bank.bank.take_loan(int(amt))\n                self.player.inventory.money += int(amt)'
new1 = '                self.bank.bank.take_loan(int(amt))\n                self.player.bank_debt = self.bank.bank.debt\n                self.player.inventory.money += int(amt)'
content = content.replace(old1, new1, 1)

# Fix 2: Sync bank_debt after repaying
old2 = '                if self.bank.bank.repay_loan(int(amt)):\n                    self.player.inventory.money -= int(amt)'
new2 = '                if self.bank.bank.repay_loan(int(amt)):\n                    self.player.bank_debt = self.bank.bank.debt\n                    self.player.inventory.money -= int(amt)'
content = content.replace(old2, new2, 1)

with open('game/game.py', 'w', encoding='utf-8') as f:
    f.write(content)

# Check if replacements were made
if old1 in content:
    print("WARNING: Loan sync NOT applied")
elif old2 in content:
    print("WARNING: Repay sync NOT applied")
else:
    print("SUCCESS: bank_debt sync applied to both loan and repay")
