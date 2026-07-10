"""
Patch JavaScript files for:
1. Combat weapon in police QTE (add fight option)
2. Dynamic per-town pricing (economy-type bonuses, supply/demand)
3. Anti-farming (price impact from trades)
4. Grey out buy buttons consistently
5. Visual character creator with backgrounds, stat bars, perks
"""
import re, os

# ----------------------------------------------------------------
# 1. js/engine.js - Better world generation with economy-based pricing
# ----------------------------------------------------------------
with open('js/engine.js', 'r', encoding='utf-8') as f:
    eng = f.read()

# Add economy-based production bonus mapping (like Python)
old_eco = "// ─── WORLD GENERATION ─────────────────────────────────────────\nfunction generateWorld(){"
new_eco = """// ─── ECONOMY PRICING BONUSES ──────────────────────────────\n// Maps economy types to product categories that are cheap there\nconst ECONOMY_BONUSES={\n  'Port City':['Food','Energy'],\n  'Industrial Hub':['Construction','Industrial'],\n  'Agrarian Town':['Food','Agriculture'],\n  'Mining Town':['Construction','Energy'],\n  'Tech Center':['Technology','Industrial'],\n  'Luxury Resort':['Luxury','Food'],\n  \"Smuggler's Den\":['Narcotics','Black Market','Military'],\n  'Military Outpost':['Military','Industrial'],\n  'Financial Center':['Luxury','Technology'],\n  'Frontier Town':['Agriculture','Construction'],\n};\n\n// ─── WORLD GENERATION ─────────────────────────────────────────\nfunction generateWorld(){"""
if old_eco in eng:
    eng = eng.replace(old_eco, new_eco, 1)
    print("[OK] ECONOMY_BONUSES added to engine.js")

# Make price generation use economy type bonuses
old_price = """    // Generate prices for all products
    const prices={};
    PRODUCTS.forEach(p=>{
      const bonus=RF(0.5,1.3);
      const wMod=0.7+wealth*0.6;
      const v=RF(0.8,1.2);
      prices[p.n]=Math.max(1,Math.round(p.p*bonus*wMod*v));
    });"""
new_price = """    // Generate prices for all products — differentiated by economy type
    const prices={};
    const econBonuses=ECONOMY_BONUSES[econ]||['Food'];
    PRODUCTS.forEach(p=>{
      // Production bonus: cheap if this city produces it
      const isProduced=econBonuses.includes(p.c);
      const prodBonus=isProduced?RF(0.4,0.7):RF(0.8,1.3);
      const wMod=0.7+wealth*0.6;
      const v=RF(0.8,1.2);
      // Supply/demand factor: each product has unique modifiers per city
      const supplyMod=RF(0.7,1.3);
      const demandMod=RF(0.7,1.3);
      prices[p.n]=Math.max(1,Math.round(p.p*prodBonus*wMod*v*(demandMod/supplyMod)));
    });"""
if old_price in eng:
    eng = eng.replace(old_price, new_price, 1)
    print("[OK] Economy-based dynamic pricing added")

# Add supply/demand tracking to city objects
old_city = """      prices,connections:{},events:[],productionBonuses:{}});"""
new_city = """      prices,connections:{},events:[],productionBonuses:{},supply:{},demand:{}});"""
if old_city in eng:
    eng = eng.replace(old_city, new_city, 1)
    print("[OK] Supply/demand tracking added to cities")

# Initialize supply/demand 
old_sd = """    PRODUCTS.forEach(p=>{
      const v=p.p*0.05*(weekly?3:1);
      const change=RF(-v,v);
      let price=city.prices[p.n]*(1+change);
      price=Math.max(1,Math.round(price));
      city.prices[p.n]=price;
    });"""
new_sd = """    PRODUCTS.forEach(p=>{
      const v=p.p*0.05*(weekly?3:1);
      const change=RF(-v,v);
      let price=city.prices[p.n]*(1+change);
      price=Math.max(1,Math.round(price));
      city.prices[p.n]=price;
      // Track supply/demand
      city.supply[p.n]=(city.supply[p.n]||1)+RF(-0.02,0.02);
      city.demand[p.n]=(city.demand[p.n]||1)+RF(-0.02,0.02);
      city.supply[p.n]=clamp(city.supply[p.n],0.2,2.5);
      city.demand[p.n]=clamp(city.demand[p.n],0.2,2.5);
    });"""
if old_sd in eng:
    eng = eng.replace(old_sd, new_sd, 1)
    print("[OK] Supply/demand drift in updatePrices")

# Add anti-farming function
old_af = """// ─── BANKING (matches Python bank.py) ────────────────────────"""
new_af = """// ─── ANTI-FARMING: price impact from player trades ───────────
function applyTradePriceImpact(city,pname,qty,isBuy){
  // Large trades affect local prices (diminishing returns)
  const impact=Math.min(isBuy?25:20,qty*(isBuy?1.5:1));
  const mult=isBuy?(1+impact/100):(1-impact/100);
  city.prices[pname]=Math.max(1,Math.round(city.prices[pname]*mult));
  const msg=isBuy?`Large purchase drove up ${pname} prices`:`Large sale suppressed ${pname} prices`;
  addLog(msg+` by ${impact}%`,'miss');
}

// ─── BANKING (matches Python bank.py) ────────────────────────"""
if old_af in eng:
    eng = eng.replace(old_af, new_af, 1)
    print("[OK] applyTradePriceImpact added")

with open('js/engine.js', 'w', encoding='utf-8') as f:
    f.write(eng)

# ----------------------------------------------------------------
# 2. js/actions.js - Anti-farming on buy/sell, grey button enhancements
# ----------------------------------------------------------------
with open('js/actions.js', 'r', encoding='utf-8') as f:
    act = f.read()

# Add anti-farming to buyProduct
old_buy = """  p.cash-=buy;
  p.cargo[name]=(p.cargo[name]||0)+1;
  p.cargoCostBasis[name]=(p.cargoCostBasis[name]||0)+buy;
  p.totalTrades++;"""
new_buy = """  p.cash-=buy;
  p.cargo[name]=(p.cargo[name]||0)+1;
  p.cargoCostBasis[name]=(p.cargoCostBasis[name]||0)+buy;
  p.totalTrades++;
  // Anti-farming: buying multiple units drives up price
  if(p.cargo[name]>=5)applyTradePriceImpact(c,name,p.cargo[name],true);"""
if old_buy in act:
    act = act.replace(old_buy, new_buy, 1)
    print("[OK] Anti-farming on buy")

# Add anti-farming to sellProduct
old_sell = """  p.cash+=sell;
  p.cargo[name]--;
  p.cargoCostBasis[name]=Math.max(0,(p.cargoCostBasis[name]||0)-costPerUnit);
  if(p.cargo[name]===0){delete p.cargo[name];delete p.cargoCostBasis[name];}
  p.totalTrades++;"""
new_sell = """  p.cash+=sell;
  // Anti-farming: selling suppresses local price
  applyTradePriceImpact(c,name,1,false);
  p.cargo[name]--;
  p.cargoCostBasis[name]=Math.max(0,(p.cargoCostBasis[name]||0)-costPerUnit);
  if(p.cargo[name]===0){delete p.cargo[name];delete p.cargoCostBasis[name];}
  p.totalTrades++;"""
if old_sell in act:
    act = act.replace(old_sell, new_sell, 1)
    print("[OK] Anti-farming on sell")

with open('js/actions.js', 'w', encoding='utf-8') as f:
    f.write(act)

# ----------------------------------------------------------------
# 3. js/ui.js - Grey buy buttons consistently, visual character creator
# ----------------------------------------------------------------
with open('js/ui.js', 'r', encoding='utf-8') as f:
    ui = f.read()

# Add character creator function
old_newgame = """G.newGame=function(){"""
new_newgame = """// ─── VISUAL CHARACTER CREATOR ──────────────────────────────
G.showCharacterCreator=function(){
  const overlay=document.createElement('div');
  overlay.id='char-creator';
  overlay.style.cssText='position:fixed;top:0;left:0;right:0;bottom:0;background:var(--bg);z-index:300;padding:20px;overflow-y:auto';
  overlay.innerHTML=renderCharCreator();
  document.body.appendChild(overlay);
};

function renderCharCreator(){
  const state=G.charCreator||{step:'name',name:'',bg:null,stats:{trade:10,travel:10,attack:10,defense:10},points:20,perkPoints:3,perks:[],diff:'normal'};
  G.charCreator=state;
  
  if(state.step==='name'){
    return `<div class="animate-in" style="max-width:500px;margin:60px auto;text-align:center">
      <div class="title-art" style="font-size:28px;margin-bottom:20px">⚡ NARCO LIFE</div>
      <div class="card glow-box" style="border-color:var(--cyan)">
        <div class="card-header" style="font-size:16px">CHARACTER CREATION</div>
        <div style="margin:20px 0">
          <label style="font-size:12px;color:var(--text2);display:block;margin-bottom:8px">ENTER YOUR TRADER NAME</label>
          <input class="input" id="char-name" placeholder="Shadow..." style="font-size:18px;padding:12px;text-align:center" 
            onkeydown="if(event.key==='Enter'){G.charCreator.name=this.value||'Shadow';G.charCreator.step='background';renderCharCreatorStep()}">
        </div>
        <button class="btn btn-green" onclick="G.charCreator.name=document.getElementById('char-name').value||'Shadow';G.charCreator.step='background';renderCharCreatorStep()">CONTINUE</button>
      </div>
    </div>`;
  }
  
  if(state.step==='background'){
    return `<div class="animate-in" style="max-width:700px;margin:20px auto">
      <div class="card-header" style="font-size:16px;text-align:center;margin-bottom:20px">CHOOSE YOUR BACKGROUND</div>
      <div class="card-grid">${BACKGROUNDS.map((bg,i)=>`
        <div class="card" style="cursor:pointer;border-color:${state.bg===i?'var(--cyan)':'var(--border)'}"
          onclick="G.charCreator.bg=${i};document.querySelectorAll('.bg-card').forEach(e=>e.style.borderColor='var(--border)');this.style.borderColor='var(--cyan)'">
          <div style="color:var(--cyan);font-weight:600;font-size:14px">${bg.n}</div>
          <div style="font-size:11px;color:var(--text2);margin:8px 0">${bg.desc}</div>
          <div style="font-size:10px;color:var(--text3)">${Object.entries(bg.stats).map(([k,v])=>`${k.toUpperCase()} ${v>0?'+':''}${v}`).join(' | ')}</div>
          <div style="font-size:10px;color:var(--yellow)">Start Money: ${Math.round(bg.money*100)}%</div>
        </div>`).join('')}
      </div>
      <div style="text-align:center;margin-top:16px">
        <button class="btn btn-green" onclick="G.charCreator.step='stats';renderCharCreatorStep()">CONTINUE</button>
      </div>
    </div>`;
  }
  
  if(state.step==='stats'){
    const remaining=state.points-((state.stats.trade-10)+(state.stats.travel-10)+(state.stats.attack-10)+(state.stats.defense-10));
    const statColors={trade:'var(--green)',travel:'var(--cyan)',attack:'var(--red)',defense:'var(--yellow)'};
    return `<div class="animate-in" style="max-width:600px;margin:20px auto">
      <div class="card-header" style="font-size:16px;text-align:center;margin-bottom:8px">ALLOCATE STATS</div>
      <div style="text-align:center;margin-bottom:16px">
        <span class="neon-green" style="font-size:18px">${remaining}</span>
        <span style="color:var(--text2)"> points remaining</span>
      </div>
      <div class="card">${Object.entries(state.stats).map(([k,v])=>`
        <div style="display:flex;align-items:center;gap:12px;padding:8px 0;border-bottom:1px solid rgba(255,255,255,.03)">
          <span style="width:80px;color:${statColors[k]};font-weight:600;text-transform:uppercase;font-size:12px">${k}</span>
          <div class="bar" style="flex:1"><div class="bar-fill" style="width:${v*2.5}%;background:${statColors[k]}"></div></div>
          <span style="width:30px;text-align:right;color:${statColors[k]};font-weight:600">${v}</span>
          <button class="btn btn-sm" onclick="G.charCreator.stats.${k}=Math.max(1,G.charCreator.stats.${k}-1);renderCharCreatorStep()" ${v<=1?'disabled':''}>-</button>
          <button class="btn btn-sm" onclick="if(${remaining}>0)G.charCreator.stats.${k}=Math.min(40,G.charCreator.stats.${k}+1);renderCharCreatorStep()" ${remaining<=0||v>=40?'disabled':''}>+</button>
        </div>`).join('')}
      </div>
      <div style="text-align:center;margin-top:16px">
        <button class="btn btn-green" onclick="G.charCreator.step='perks';renderCharCreatorStep()">CONTINUE</button>
      </div>
    </div>`;
  }
  
  if(state.step==='perks'){
    return `<div class="animate-in" style="max-width:700px;margin:20px auto">
      <div class="card-header" style="font-size:16px;text-align:center;margin-bottom:8px">SELECT PERKS</div>
      <div style="text-align:center;margin-bottom:16px">
        <span class="neon-yellow" style="font-size:18px">${state.perkPoints}</span>
        <span style="color:var(--text2)"> perk points available</span>
      </div>
      <div class="card-grid">${PERKS.map((pk,i)=>{
        const owned=state.perks.includes(i);
        const canAfford=state.perkPoints>=pk.cost;
        const reqMet=!pk.req||state.stats[pk.req]>=15;
        const canBuy=!owned&&canAfford&&reqMet;
        return `<div class="card" style="border-color:${owned?'var(--green)':canBuy?'var(--cyan)':'rgba(255,255,255,.1)'};opacity:${owned||canBuy?'1':'.5'}">
          <div style="display:flex;justify-content:space-between;align-items:center">
            <div style="color:${owned?'var(--green)':'var(--cyan)'};font-weight:600;font-size:13px">${pk.n}</div>
            <span style="font-size:10px;color:var(--text2)">Cost: ${pk.cost}pts</span>
          </div>
          <div style="font-size:11px;color:var(--text2);margin:6px 0">${pk.desc}</div>
          <div style="font-size:10px;color:var(--text3)">${pk.effect}</div>
          ${pk.req?`<div style="font-size:9px;color:${reqMet?'var(--green)':'var(--red)'}">Requires: ${pk.req.toUpperCase()} 15+</div>`:''}
          ${owned?'<span class="neon-green" style="font-size:10px">✓ SELECTED</span>':
            `<button class="btn btn-sm mt-1" ${canBuy?'':`disabled`} onclick="if(${canBuy}){G.charCreator.perks.push(${i});G.charCreator.perkPoints-=${pk.cost};renderCharCreatorStep()}">Select</button>`}
        </div>`;
      }).join('')}
      </div>
      ${state.perks.length?`<div class="card mt-2">
        <div class="card-header" style="font-size:12px">SELECTED PERKS</div>
        <div style="display:flex;gap:8px;flex-wrap:wrap">${state.perks.map(i=>`<span class="pill active" onclick="G.charCreator.perks=G.charCreator.perks.filter(p=>p!==${i});G.charCreator.perkPoints+=PERKS[${i}].cost;renderCharCreatorStep()">${PERKS[i].n} ✕</span>`).join('')}</div>
      </div>`:''}
      <div style="text-align:center;margin-top:16px">
        <button class="btn btn-green" onclick="G.charCreator.step='diff';renderCharCreatorStep()">DONE WITH PERKS</button>
      </div>
    </div>`;
  }
  
  if(state.step==='diff'){
    return `<div class="animate-in" style="max-width:500px;margin:20px auto">
      <div class="card-header" style="font-size:16px;text-align:center;margin-bottom:16px">DIFFICULTY</div>
      <div class="card-grid">${Object.entries(DIFFICULTY).map(([key,d])=>`
        <div class="card" style="cursor:pointer;border-color:${state.diff===key?'var(--red)':'var(--border)'}" onclick="G.charCreator.diff='${key}';renderCharCreatorStep()">
          <div style="color:var(--red);font-weight:600;font-size:14px">${d.label}</div>
          <div style="font-size:11px;color:var(--text2);margin:4px 0">${d.desc}</div>
          <div style="font-size:10px;color:var(--text3)">$start: ${fmt(d.money)} | Cargo: ${d.cargo}</div>
        </div>`).join('')}
      </div>
      <div style="text-align:center;margin-top:16px">
        <button class="btn btn-green" onclick="confirmAndCreateChar()">CREATE CHARACTER</button>
      </div>
    </div>`;
  }
  return '';
}

function renderCharCreatorStep(){
  const el=document.getElementById('char-creator');
  if(el)el.innerHTML=renderCharCreator();
}

function confirmAndCreateChar(){
  const state=G.charCreator;
  const bg=BACKGROUNDS[state.bg||0];
  const name=state.name||'Shadow';
  
  G.player=createPlayer(name,state.diff in DIFFICULTY?state.diff:'normal');
  G.player.background=bg.n;
  G.player.charStats={...state.stats};
  G.player.perks=state.perks.map(i=>PERKS[i].n);
  
  // Apply background stats
  Object.entries(bg.stats).forEach(([k,v])=>{G.player.charStats[k]+=v});
  const cs=G.player.charStats;
  G.player.skills.neg+=Math.round(cs.trade/3);
  G.player.skills.business+=Math.round(cs.trade/3);
  G.player.skills.nav+=Math.round(cs.travel/2);
  G.player.skills.combat+=Math.round(cs.attack/2);
  G.player.skills.lead+=Math.round(cs.defense/3);
  G.player.cash=Math.round(G.player.cash*bg.money);
  
  // Apply Loaded Pockets perk
  if(state.perks.some(i=>PERKS[i].effect==='money'))G.player.cash=Math.round(G.player.cash*1.5);
  // Apply Pack Mule perk
  if(state.perks.some(i=>PERKS[i].effect==='cargo'))G.player.cargoMax=Math.round(G.player.cargoMax*1.3);
  
  G.world=generateWorld();
  generateNews();
  
  document.getElementById('title-screen').style.display='none';
  document.getElementById('char-creator')?.remove();
  $('top-bar').classList.remove('hidden');
  $('main').classList.remove('hidden');
  $('log-bar').classList.remove('hidden');
  updateTopBar();
  showScreen('city');
  addLog('Welcome to the underworld, '+name+'!','hit');
  addLog('Background: '+bg.n+' — '+bg.desc);
}

G.newGame=function(){"""
if old_newgame in ui:
    ui = ui.replace(old_newgame, new_newgame, 1)
    print("[OK] Character creator added to ui.js")

# Add grey buy button enhancements to renderMarket - ensure ALL buy buttons check affordability
old_market = """          <td><button class=\"btn btn-sm\" onclick=\"buyProduct('${pr.n}')\">B</button>
          ${own?`<button class=\"btn btn-sm btn-green\" onclick=\"sellProduct('${pr.n}')\">S</button>`:''}</td>"""
new_market = """          <td><button class=\"btn btn-sm\" onclick=\"buyProduct('${pr.n}')\" ${p.cash<calcBuy(c,pr.n)?'disabled style=\"opacity:.4\"':''}>B</button>
          ${own?`<button class=\"btn btn-sm btn-green\" onclick=\"sellProduct('${pr.n}')\">S</button>`:''}</td>"""
if old_market in ui:
    ui = ui.replace(old_market, new_market, 1)
    print("[OK] Grey buy buttons in market")

# Grey buy buttons in black market
old_bm = """          <td><button class=\"btn btn-sm\" onclick=\"buyProduct('${pr.n}',true)\">B</button>
          ${own?`<button class=\"btn btn-sm btn-green\" onclick=\"sellProduct('${pr.n}',true)\">S</button>`:''}</td>"""
new_bm = """          <td><button class=\"btn btn-sm\" onclick=\"buyProduct('${pr.n}',true)\" ${p.cash<calcBuy(c,pr.n)?'disabled style=\"opacity:.4\"':''}>B</button>
          ${own?`<button class=\"btn btn-sm btn-green\" onclick=\"sellProduct('${pr.n}',true)\">S</button>`:''}</td>"""
if old_bm in ui:
    ui = ui.replace(old_bm, new_bm, 1)
    print("[OK] Grey buy buttons in black market")

# Add fight button to police QTE (use weapon against police)
old_qte = """      <div style=\"margin:20px 0\">
        <button class=\"btn btn-green\" onclick=\"qteAction('talk')\">💬 Talk</button>
        <button class=\"btn btn-yellow\" onclick=\"qteAction('bribe')\">💰 Bribe ($200)</button>
        <button class=\"btn btn-red\" onclick=\"qteAction('run')\">🏃 Run</button>
      </div>"""
new_qte = """      <div style=\"margin:20px 0\">
        <button class=\"btn btn-green\" onclick=\"qteAction('talk')\">💬 Talk</button>
        <button class=\"btn btn-yellow\" onclick=\"qteAction('bribe')\">💰 Bribe ($200)</button>
        <button class=\"btn\" onclick=\"qteAction('fight')\">🔫 Fight</button>
        <button class=\"btn btn-red\" onclick=\"qteAction('run')\">🏃 Run</button>
      </div>"""
if old_qte in ui:
    ui = ui.replace(old_qte, new_qte, 1)
    print("[OK] Fight button added to police QTE")

with open('js/ui.js', 'w', encoding='utf-8') as f:
    f.write(ui)

# ----------------------------------------------------------------
# 4. js/actions.js - Add fight action to police QTE
# ----------------------------------------------------------------
with open('js/actions.js', 'r', encoding='utf-8') as f:
    act = f.read()

# Add fight option to qteAction
old_fight = """  }else if(action==='run'){"""
new_fight = """  }else if(action==='fight'){
    const p=G.player;
    const w=p.weapons[p.equipped]||null;
    if(w&&w.currentAmmo>0){
      const dmg=Math.round(w.dmg*RF(0.8,1.2));
      const isCrit=Math.random()<w.crit;
      const final=isCrit?Math.round(dmg*1.8):dmg;
      w.currentAmmo--;
      qte.score+=final*2;
      addLog('You shot at the cops!','hit');
      if(Math.random()<0.3){
        addLog('Some officers down! They retreat!','crit');
        qte.score=300; // Immediate win
      }else{
        addLog('The rest are closing in!','dmg');
        p.heat=Math.min(100,p.heat+30);
        p.wanted=Math.min(5,p.wanted+2);
      }
    }else{
      addLog('No ammo! You resort to fists...','dmg');
      qte.score+=Math.random()<0.3?50:0;
      p.heat=Math.min(100,p.heat+15);
    }
  }else if(action==='run'){"""
if old_fight in act:
    act = act.replace(old_fight, new_fight, 1)
    print("[OK] Fight action added to police QTE")

with open('js/actions.js', 'w', encoding='utf-8') as f:
    f.write(act)

print(f"\n=== JS patches complete! ===")
