"""Fix critical JS issues: (1) loan penalty to match Python 10-20%, (2) travel animation timing"""
import os

BASE = os.getcwd()

def patch_file(relpath, replacements):
    fpath = os.path.join(BASE, relpath)
    with open(fpath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    count = 0
    for old, new in replacements:
        if old in content:
            content = content.replace(old, new, 1)
            count += 1
            print(f"  {relpath}: Applied #{count}")
        else:
            print(f"  {relpath}: WARNING - pattern #{count+1} NOT FOUND!")
            print(f"    First 80 chars: {old[:80]}")
    
    with open(fpath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"  {relpath}: Saved ({count}/", len(replacements), ")")
    return count

print("=" * 60)
print("FIX 1: JS loan penalty to match Python 10-20%")
print("=" * 60)

patch_file("js/engine.js", [
    # Replace applyPeriodicInterest to use 10-20% of loan like Python
    (
        "function applyPeriodicInterest(){\n"
        "  // Called every 3-4 days\n"
        "  const p=G.player;\n"
        "  if(p.bankDebt>0){\n"
        "    const periodRate=p.interestRate*0.1; // ~10% of monthly rate per period\n"
        "    const interest=Math.max(1,Math.round(p.bankDebt*periodRate));\n"
        "    p.bankDebt+=interest;\n"
        "    // Recalculate scaling interest\n"
        "    p.interestRate=0.05+(p.bankDebt/1000)*0.015;\n"
        "    return interest;\n"
        "  }\n"
        "  return 0;\n"
        "}",
        
        "function applyPeriodicInterest(){\n"
        "  // 10-20% penalty on loan every 3-4 days (matches Python)\n"
        "  const p=G.player;\n"
        "  if(p.bankDebt>0){\n"
        "    const penaltyPct=0.10+Math.random()*0.10;\n"
        "    var penalty=Math.max(10,Math.round(p.bankDebt*penaltyPct));\n"
        "    // Try to auto-pay from wallet first\n"
        "    var autoPayment=Math.min(p.bankDebt,Math.min(p.cash,penalty));\n"
        "    if(autoPayment>0){\n"
        "      p.cash-=autoPayment;\n"
        "      p.bankDebt-=autoPayment;\n"
        "      var remaining=penalty-autoPayment;\n"
        "    }else{var remaining=penalty}\n"
        "    if(remaining>0){p.bankDebt+=remaining}\n"
        "    // Recalculate scaling interest rate\n"
        "    p.interestRate=0.05+(p.bankDebt/1000)*0.015;\n"
        "    return penalty;\n"
        "  }\n"
        "  return 0;\n"
        "}"
    )
])

print()
print("=" * 60)
print("FIX 2: Travel animation timing - use callback pattern")
print("=" * 60)

# Read the current doTravel function
with open(os.path.join(BASE, "js/actions.js"), "r", encoding="utf-8") as f:
    actions_js = f.read()

# Find and replace doTravel to use callback
old_doTravel_start = "function doTravel(destIdx){\n"
old_doTravel = (
    "  showTravelAnimation(dest.name,days);\n"
    "  // Random encounter during travel\n"
    "  const encounterRate=DIFFICULTY[p.diff]?.enc||0.3;\n"
    "  if(Math.random()<encounterRate){\n"
    "    const event=pick(TRAVEL_EVENTS);\n"
    "    startTravelEvent(event);\n"
    "    return;\n"
    "  }\n"
    "  // Generate new news occasionally\n"
    "  if(R(1,7)===1)generateNews();\n"
    "  updateTopBar();showScreen('city');\n"
)

new_doTravel_after_animation = (
    "  // Animation will call onComplete callback after it finishes\n"
    "  showTravelAnimation(dest.name,days,function(){\n"
    "    // Random encounter during travel\n"
    "    const encounterRate=DIFFICULTY[p.diff]?.enc||0.3;\n"
    "    if(Math.random()<encounterRate){\n"
    "      const event=pick(TRAVEL_EVENTS);\n"
    "      startTravelEvent(event);\n"
    "      return;\n"
    "    }\n"
    "    // Generate new news occasionally\n"
    "    if(R(1,7)===1)generateNews();\n"
    "    updateTopBar();showScreen('city');\n"
    "  });\n"
)

if old_doTravel in actions_js:
    actions_js = actions_js.replace(old_doTravel, new_doTravel_after_animation, 1)
    with open(os.path.join(BASE, "js/actions.js"), "w", encoding="utf-8") as f:
        f.write(actions_js)
    print("  js/actions.js: Updated doTravel to use callback")
else:
    print("  js/actions.js: WARNING - travel pattern not found!")
    print(f"  Looking for: {old_doTravel[:100]}...")

# Now update showTravelAnimation in engine.js to accept and call callback
with open(os.path.join(BASE, "js/engine.js"), "r", encoding="utf-8") as f:
    engine_js = f.read()

# Replace showTravelAnimation signature to accept callback
old_sig = "function showTravelAnimation(destName,days){"
new_sig = "function showTravelAnimation(destName,days,onComplete){"
if old_sig in engine_js:
    engine_js = engine_js.replace(old_sig, new_sig, 1)
    # Add callback call when animation finishes
    old_cleanup = "overlay.style.opacity='0';setTimeout(function(){overlay.remove()},500);"
    new_cleanup = "overlay.style.opacity='0';setTimeout(function(){overlay.remove();if(typeof onComplete==='function')onComplete();},500);"
    if old_cleanup in engine_js:
        engine_js = engine_js.replace(old_cleanup, new_cleanup, 1)
        with open(os.path.join(BASE, "js/engine.js"), "w", encoding="utf-8") as f:
            f.write(engine_js)
        print("  js/engine.js: Updated showTravelAnimation with callback")
    else:
        print("  js/engine.js: WARNING - animation cleanup pattern not found!")
else:
    print("  js/engine.js: WARNING - showTravelAnimation signature not found!")

print()
print("DONE!")
