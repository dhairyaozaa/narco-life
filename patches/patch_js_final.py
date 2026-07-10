"""Apply remaining JS changes: showTravelAnimation to engine.js, refuel UI to ui.js"""
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def patch_file(relpath, replacements):
    fpath = os.path.join(BASE, relpath)
    with open(fpath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    count = 0
    for old, new in replacements:
        if old in content:
            content = content.replace(old, new, 1)
            count += 1
            print(f"  {relpath}: Applied replacement #{count}")
        else:
            print(f"  {relpath}: WARNING - pattern #{count+1} NOT FOUND!")
            print(f"    Looking for: {old[:100]}...")
    
    with open(fpath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"  {relpath}: Saved ({count} replacements applied)")
    return count

print("=" * 60)
print("PATCH 1: Add showTravelAnimation to engine.js")
print("=" * 60)

patch_file("js/engine.js", [
    (
        "function refuelShip(){",
        "function showTravelAnimation(destName,days){\n"
        "  var overlay=document.createElement(\"div\");\n"
        '  overlay.id="travel-overlay";\n'
        '  overlay.style.cssText="position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,.85);z-index:9999;display:flex;flex-direction:column;align-items:center;justify-content:center;transition:opacity .5s";\n'
        '  overlay.innerHTML=\'<div style="text-align:center;padding:40px">\'\n'
        '    +\'<div style="font-size:32px;margin-bottom:16px">\\u{1F5FA}\\uFE0F</div>\'\n'
        '    +\'<div class="neon" style="font-size:24px;margin-bottom:12px">TRAVELING...</div>\'\n'
        '    +\'<div style="color:var(--text2);font-size:14px;margin-bottom:20px">En route to <span class="neon-green">\'+destName+\'</span></div>\'\n'
        '    +\'<div style="color:var(--text3);font-size:12px;margin-bottom:16px">\'+days+\' day\'+(days>1?"s":"")+\' at sea</div>\'\n'
        '    +\'<div class="bar" style="width:300px;height:8px;margin:0 auto"><div id="travel-progress" class="bar-fill" style="width:0%;background:linear-gradient(90deg,var(--cyan),var(--green));transition:width 2s"></div></div>\'\n'
        '    +\'<div id="travel-log" style="color:var(--text3);font-size:11px;margin-top:16px">Departing...</div>\'\n'
        '    +"</div>";\n'
        '  document.body.appendChild(overlay);\n'
        '  var bar=document.getElementById("travel-progress");\n'
        '  var logEl=document.getElementById("travel-log");\n'
        '  var stages=["Navigating open waters...","Passing through trade routes...","Approaching destination...","Arriving..."];\n'
        '  var step=0;\n'
        '  bar.style.width="25%";\n'
        '  if(logEl)logEl.textContent=stages[0];\n'
        '  var interval=setInterval(function(){\n'
        "    step++;\n"
        '    if(step<4){bar.style.width=(step*25)+"%";if(logEl)logEl.textContent=stages[step-1]||"";}\n'
        '    if(step>=5){clearInterval(interval);overlay.style.opacity="0";setTimeout(function(){overlay.remove()},500);}\n'
        "  },500);\n"
        "}\n\n"
        "function refuelShip(){\n"
        "  const p=G.player,c=G.world[p.currentCity];\n"
        "  const fuelPrice=c.fuel||40;\n"
        "  const maxFuel=p.fuelMax-p.fuel;\n"
        "  if(maxFuel<=0){addLog(\"Fuel tank already full!\",\"dmg\");return}\n"
        '  const amt=prompt("Refuel how many? (Max: "+maxFuel+", Price: $"+fuelPrice+"/unit)",""+maxFuel+");\n'
        "  if(!amt)return;\n"
        "  const units=Math.max(0,Math.min(maxFuel,Math.floor(Number(amt))));\n"
        "  if(units<=0||isNaN(units))return;\n"
        "  const cost=units*fuelPrice;\n"
        "  if(p.cash<cost){addLog(\"Not enough cash!\",\"dmg\");return}\n"
        "  p.cash-=cost;\n"
        "  p.fuel+=units;\n"
        '  addLog("Refueled "+units+" units for $"+fmt(cost),"hit");\n'
        "  updateTopBar();showScreen(\"ship\");\n"
        "}"
    )
])

print()
print("=" * 60)
print("PATCH 2: Add refuel section to renderShip() in ui.js")
print("=" * 60)

# For ui.js, we need to find and insert the refuel card
# The renderShip function should have a REPAIR card we can insert before
ui_path = os.path.join(BASE, "js/ui.js")
with open(ui_path, "r", encoding="utf-8") as f:
    ui_content = f.read()

# Find REPAIR section and add REFUEL before it
old_repair = (
    '    <div class="card mt-2">\n'
    '      <div class="card-header">REPAIR</div>\n'
    '      <div style="font-size:12px">Hull: ${p.hp}/${p.maxHp} — Repair cost: $${fmt(Math.round((p.maxHp-p.hp)*2))}</div>\n'
    '      <button class="btn btn-sm btn-green mt-1" onclick="repairShip()" ${p.hp>=p.maxHp?\'disabled style="opacity:.5"\':\'\'}>Repair</button>\n'
    '    </div>\n'
    '  </div>`;\n'
    '}\n'
)

new_with_refuel = (
    '    <div class="card mt-2">\n'
    '      <div class="card-header">REFUEL</div>\n'
    '      <div style="font-size:12px">Fuel: ${p.fuel}/${p.fuelMax} - Price: $${fmt(G.world[p.currentCity].fuel||40)}/unit</div>\n'
    '      <button class="btn btn-sm btn-cyan mt-1" onclick="refuelShip()" ${p.fuel>=p.fuelMax?\'disabled style="opacity:.5"\':\'\'}>Refuel</button>\n'
    '    </div>\n'
    '    <div class="card mt-2">\n'
    '      <div class="card-header">REPAIR</div>\n'
    '      <div style="font-size:12px">Hull: ${p.hp}/${p.maxHp} — Repair cost: $${fmt(Math.round((p.maxHp-p.hp)*2))}</div>\n'
    '      <button class="btn btn-sm btn-green mt-1" onclick="repairShip()" ${p.hp>=p.maxHp?\'disabled style="opacity:.5"\':\'\'}>Repair</button>\n'
    '    </div>\n'
    '  </div>`;\n'
    '}\n'
)

if old_repair in ui_content:
    ui_content = ui_content.replace(old_repair, new_with_refuel, 1)
    print("  js/ui.js: Added REFUEL card before REPAIR")
else:
    print("  js/ui.js: WARNING - REPAIR pattern not found!")
    # Try alternative without the newline at the end
    alt_old = old_repair.rstrip("\n")
    if alt_old in ui_content:
        ui_content = ui_content.replace(alt_old, new_with_refuel.rstrip("\n"), 1)
        print("  js/ui.js: Added REFUEL (alternative pattern)")

with open(ui_path, "w", encoding="utf-8") as f:
    f.write(ui_content)

print()
print("=" * 60)
print("PATCH 3: Add btn-cyan CSS if not already present")
print("=" * 60)

css_path = os.path.join(BASE, "css/styles.css")
with open(css_path, "r", encoding="utf-8") as f:
    css = f.read()

if ".btn-cyan" not in css:
    btn_yellow_pos = css.find(".btn-yellow{")
    if btn_yellow_pos >= 0:
        brace_end = css.find("}", btn_yellow_pos)
        insert_pos = brace_end + 1
        css = css[:insert_pos] + "\n.btn-cyan{border-color:var(--cyan);color:var(--cyan);background:rgba(0,240,255,.08)}" + css[insert_pos:]
        with open(css_path, "w", encoding="utf-8") as f:
            f.write(css)
        print("  css/styles.css: Added .btn-cyan class")
    else:
        print("  css/styles.css: Could not find insertion point for btn-cyan")
else:
    print("  css/styles.css: .btn-cyan already exists")

print()
print("DONE!")
