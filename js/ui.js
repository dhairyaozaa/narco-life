// ═══════════════════════════════════════════════════════════════
// NARCO LIFE — UI Rendering Engine
// All screen renderers, sidebar, modals, initialization
// ═══════════════════════════════════════════════════════════════

const $=id=>document.getElementById(id);
const $$=sel=>document.querySelectorAll(sel);

// ─── TOP BAR ──────────────────────────────────────────────────
function updateTopBar(){
  const p=G.player;if(!p)return;
  $('s-name').textContent=p.name;
  $('s-money').textContent='$'+fmt(p.cash);
  const tc=Object.values(p.cargo).reduce((a,b)=>a+b,0);
  $('s-cargo').textContent=tc+'/'+p.cargoMax;
  $('s-fuel').style.width=(p.fuel/p.fuelMax*100)+'%';
  $('s-hp').style.width=(p.hp/p.maxHp*100)+'%';
  $('s-heat').style.width=p.heat+'%';
  $('s-day').textContent=`D${p.day}/M${p.month}/Y${p.year}`;
  $('s-wanted').textContent='★'.repeat(p.wanted)+'☆'.repeat(5-p.wanted);
  if(p.heat>60)$('s-heat').parentElement.className='bar bar-red';
  else if(p.heat>30)$('s-heat').parentElement.className='bar bar-yellow';
  else $('s-heat').parentElement.className='bar bar-green';
}

// ─── LOG BAR ──────────────────────────────────────────────────
function addLog(msg,type=''){
  G.logs.push({msg,type});
  const el=$('log-bar');
  if(el){
    el.innerHTML=G.logs.slice(-8).map(l=>`<div class="${l.type}">${l.msg}</div>`).join('');
    el.scrollTop=el.scrollHeight;
  }
}

// ─── SCREEN NAVIGATION ────────────────────────────────────────
function showScreen(name){
  G.screen=name;
  renderSidebar();
  const c=$('content');
  c.style.opacity=0;
  setTimeout(()=>{
    renderContent();
    c.style.opacity=1;
    c.style.transition='opacity .3s';
    updateTopBar();
  },150);
}

// ─── SIDEBAR ──────────────────────────────────────────────────
function renderSidebar(){
  const items=[
    {key:'city',icon:'📍',label:'City'},
    {key:'market',icon:'🛒',label:'Market'},
    {key:'blackmarket',icon:'🏴',label:'Black Market'},
    {key:'weaponshop',icon:'⚔️',label:'Shop'},
    {key:'travel',icon:'🗺️',label:'Travel'},
    {key:'crew',icon:'👥',label:'Crew'},
    {key:'ship',icon:'🚢',label:'Ship'},
    {key:'inventory',icon:'🎒',label:'Inventory'},
    {key:'bank',icon:'🏦',label:'Bank'},
    {key:'warehouse',icon:'📦',label:'Warehouse'},
    {key:'news',icon:'📰',label:'Newspaper'},
    {key:'skills',icon:'📊',label:'Skills'},
    {key:'character',icon:'👤',label:'Character'},
    {key:'factions',icon:'🤝',label:'Factions'},
    {key:'crimes',icon:'🦹',label:'Crimes'},
    {key:'routeplanner',icon:'🗺️',label:'Routes'},
    {key:'intel',icon:'💡',label:'Intel'},
  ];
  $('sidebar').innerHTML=items.map(i=>
    `<div class="side-item${G.screen===i.key?' active':''}" onclick="showScreen('${i.key}')">
      <span class="icon">${i.icon}</span><span>${i.label}</span>
    </div>`
  ).join('');
}

// ─── CONTENT ROUTER ───────────────────────────────────────────
function renderContent(){
  const c=$('content');
  const fn={
    city:renderCity,market:renderMarket,blackmarket:renderBlackMarket,
    weaponshop:renderWeaponShop,travel:renderTravel,
    crew:renderCrew,ship:renderShip,inventory:renderInventory,
    bank:renderBank,warehouse:renderWarehouse,news:renderNews,
    skills:renderSkills,character:renderCharacter,
    combat:renderCombat,qte:renderQTE,event:renderEvent,
    gameover:renderGameOver,factions:renderFactions,crimes:renderCrimes,
    routeplanner:renderRoutePlanner,intel:renderMarketIntelligence,
    crimeminigame:renderMinigameContent,
  };
  if(fn[G.screen])c.innerHTML=fn[G.screen]();
  else c.innerHTML='<div class="animate-in" style="padding:40px;text-align:center;color:var(--text3)">Select a destination</div>';
}

// ═══════════════════════════════════════════════════════════════
// SCREEN RENDERERS
// ═══════════════════════════════════════════════════════════════

function renderCity(){
  const p=G.player,c=G.world[p.currentCity];
  const preview=PRODUCTS.filter(pr=>pr.leg&&pr.n in c.prices).sort((a,b)=>c.prices[a.n]-c.prices[b.n]).slice(0,5);
  const illegalCount=PRODUCTS.filter(pr=>!pr.leg&&pr.n in c.prices).length;
  // Check for smuggler (only once per city visit)
  if(!_smugglerChecked)G.smuggler=checkSmugglerEncounter();
  // Get enforcement response and wanted status
  const enforcement=getEnforcementResponse();
  const wanted=getWantedStatus();
  // Police raid check for wanted level
  if(p.wanted>=2&&Math.random()<0.1*p.wanted&&typeof startPoliceQTE==='function'){
    addLog("Police raid! Quick, evade!","dmg");
    startPoliceQTE();
  }
  return`<div class="animate-in">
    ${enforcement.desc?`<div class="card" style="border-color:var(--red);background:rgba(255,45,85,.05)">
      <div style="font-size:11px;color:var(--red);font-weight:600">🚨 ENFORCEMENT: ${enforcement.desc}</div>
    </div>`:''}
    ${wanted.level>=2?`<div class="card" style="border-color:var(--yellow);background:rgba(255,214,0,.05)">
      <div style="font-size:11px;color:var(--yellow)">⭐ WANTED: ${wanted.desc} | Bounty: $${fmt(wanted.bounty)}</div>
      ${wanted.warrants.length?`<div style="font-size:10px;color:var(--text2);margin-top:4px">Warrants: ${wanted.warrants.join(', ')}</div>`:''}
      ${wanted.banned.length?`<div style="font-size:10px;color:var(--red);margin-top:2px">🚫 Banned from: ${wanted.banned.join(', ')}</div>`:''}
    </div>`:''}
    <div class="card glow-box" style="border-color:rgba(0,240,255,.3)">
      <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px">
        <div>
          <div class="card-header" style="font-size:18px;margin-bottom:4px">📍 ${c.name}</div>
          <div style="color:var(--text2);font-size:12px">${c.backstory}</div>
        </div>
        <div style="text-align:right;font-size:11px;color:var(--text2)">
          <div>Region: <span class="neon">${c.region}</span></div>
          <div>Economy: <span style="color:var(--yellow)">${c.economy}</span></div>
          <div>Pop: ${fmt(c.pop)} | Port: ${'★'.repeat(c.port)}${'☆'.repeat(5-c.port)}</div>
          <div>Tax: ${(c.tax*100).toFixed(0)}% | Crime: ${(c.crime*100).toFixed(0)}%</div>
          <div>Police: <span style="color:var(--cyan)">${(c.police*100).toFixed(0)}%</span></div>
        </div>
      </div>
    </div>
    ${G.smuggler?`<div class="card" style="border-color:var(--red);cursor:pointer" onclick="talkSmuggler()">
      <div style="color:var(--red);font-weight:600">🕵️ A shady figure approaches... ${G.smuggler.name} offers ${G.smuggler.offers.length} items at discounted prices!</div>
      <div style="font-size:11px;color:var(--text2)">Click to browse — Heat will increase!</div>
    </div>`:''}
    <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px">
      <button class="btn" onclick="showScreen('market')">🛒 Market</button>
      <button class="btn btn-red" onclick="showScreen('blackmarket')">🏴 Black Market</button>
      <button class="btn" onclick="showScreen('weaponshop')">⚔️ Shop</button>
      <button class="btn" onclick="showScreen('travel')">🗺️ Travel</button>
      <button class="btn btn-green" onclick="doAdvanceDay()">⏰ Next Day</button>
      <button class="btn btn-yellow" onclick="saveGame()">💾 Save</button>
    </div>
    <div class="card">
      <div class="card-header">QUICK MARKET PREVIEW</div>
      <table class="tbl"><thead><tr><th>Product</th><th>Price</th><th>vs Base</th></tr></thead><tbody>
      ${preview.map(pr=>{
        const ratio=c.prices[pr.n]/pr.p;
        const cls=ratio<.7?'cheap':ratio>1.3?'expensive':'';
        const ind=ratio<.7?'▼▼ CHEAP':ratio>1.3?'▲▲ EXPENSIVE':'—';
        return`<tr><td>${pr.n}</td><td class="${cls}">$${fmt(c.prices[pr.n])}</td><td class="${cls}">${ind}</td></tr>`;
      }).join('')}
      </tbody></table>
      ${illegalCount?`<div style="color:var(--red);font-size:11px;margin-top:8px">🏴 ${illegalCount} illegal items in Black Market</div>`:''}
    </div>
  </div>`;
}

function renderMarket(){
  const p=G.player,c=G.world[p.currentCity];
  let items=PRODUCTS.filter(pr=>pr.leg&&pr.n in c.prices);
  if(G.marketFilter!=='All')items=items.filter(pr=>pr.c===G.marketFilter);
  if(G.marketSearch){const s=G.marketSearch.toLowerCase();items=items.filter(pr=>pr.n.toLowerCase().includes(s))}
  if(G.marketSort==='buy')items.sort((a,b)=>calcBuy(c,a.n)-calcBuy(c,b.n));
  else if(G.marketSort==='sell')items.sort((a,b)=>calcSell(c,b.n)-calcSell(c,a.n));
  else if(G.marketSort==='name')items.sort((a,b)=>a.n.localeCompare(b.n));
  else if(G.marketSort==='cat')items.sort((a,b)=>a.c.localeCompare(b.c)||a.p-b.p);
  else items.sort((a,b)=>(calcSell(c,b.n)-calcBuy(c,b.n))-(calcSell(c,a.n)-calcBuy(c,a.n)));
  const cats=['All',...new Set(PRODUCTS.filter(pr=>pr.leg).map(pr=>pr.c))];
  // Split into 3 columns
  const colCount=3;
  const cols=Array.from({length:colCount},()=>[]);
  items.forEach((item,i)=>cols[i%colCount].push({item,idx:i}));
  return`<div class="animate-in">
    <div class="card-header" style="font-size:16px;margin-bottom:8px">🛒 MARKET — ${c.name}</div>
    <div style="display:flex;gap:8px;margin-bottom:8px;flex-wrap:wrap;align-items:center">
      <span class="stat-label">Filter:</span>
      ${cats.map(ct=>`<span class="pill${G.marketFilter===ct?' active':''}" onclick="G.marketFilter='${ct}';showScreen('market')">${ct}</span>`).join('')}
    </div>
    <div style="display:flex;gap:8px;margin-bottom:12px;align-items:center">
      <span class="stat-label">Sort:</span>
      ${[['buy','Buy ↑'],['sell','Sell ↓'],['name','Name'],['cat','Category'],['profit','Profit']].map(([k,l])=>
        `<span class="pill${G.marketSort===k?' active':''}" onclick="G.marketSort='${k}';showScreen('market')">${l}</span>`).join('')}
      <input class="input" style="width:150px" placeholder="Search..." value="${G.marketSearch}" onchange="G.marketSearch=this.value;showScreen('market')">
    </div>
    <div style="font-size:11px;color:var(--text2);margin-bottom:8px">Cash: <span class="neon-green">$${fmt(p.cash)}</span> | Cargo: ${Object.values(p.cargo).reduce((a,b)=>a+b,0)}/${p.cargoMax}</div>
    <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px;max-height:calc(100vh - 280px);overflow-y:auto">
    ${cols.map(col=>`<div>
      <table class="tbl"><thead><tr><th>#</th><th>Product</th><th>Buy</th><th>Sell</th><th>Own</th><th></th></tr></thead><tbody>
      ${col.map(({item:pr,idx})=>{
        const buy=calcBuy(c,pr.n),sell=calcSell(c,pr.n);
        const ratio=buy/pr.p;
        const cls=ratio<.7?'cheap':ratio>1.3?'expensive':'';
        const own=p.cargo[pr.n]||0;
        const stock=RF(0.3,1);
        const sk=stock>.7?'<span style="color:var(--green)">H</span>':stock>.4?'<span style="color:var(--yellow)">M</span>':'<span style="color:var(--red)">L</span>';
        return`<tr>
          <td style="color:var(--cyan)">${idx+1}</td>
          <td style="font-size:11px">${pr.n}</td>
          <td class="${cls}" style="font-size:11px">$${fmt(buy)}</td>
          <td style="color:var(--green);font-size:11px">$${fmt(sell)}</td>
          <td>${sk} ${own}</td>
          <td><button class="btn btn-sm" onclick="buyProduct('${pr.n}')" ${p.cash<calcBuy(c,pr.n)?'disabled style="opacity:.4"':''}>B</button>
          ${own?`<button class="btn btn-sm btn-green" onclick="sellProduct('${pr.n}')">S</button>`:''}</td>
        </tr>`;
      }).join('')}
      </tbody></table></div>`).join('')}
    </div>
  </div>`;
}

function renderBlackMarket(){
  const p=G.player,c=G.world[p.currentCity];
  let items=PRODUCTS.filter(pr=>!pr.leg&&pr.n in c.prices);
  if(G.marketSearch){const s=G.marketSearch.toLowerCase();items=items.filter(pr=>pr.n.toLowerCase().includes(s))}
  items.sort((a,b)=>(calcSell(c,b.n)-calcBuy(c,b.n))-(calcSell(c,a.n)-calcBuy(c,a.n)));
  const cols=[[],[]];
  items.forEach((item,i)=>cols[i%2].push({item,idx:i}));
  return`<div class="animate-in">
    <div class="card-header neon-red" style="font-size:16px;margin-bottom:8px">🏴 BLACK MARKET — ${c.name}</div>
    <div style="font-size:11px;color:var(--red);margin-bottom:8px">⚠ Every purchase adds 3-10 Heat! Illegal goods risk confiscation!</div>
    <div style="display:flex;gap:8px;margin-bottom:12px">
      <input class="input" style="width:200px" placeholder="Search..." value="${G.marketSearch}" onchange="G.marketSearch=this.value;showScreen('blackmarket')">
    </div>
    <div style="display:grid;grid-template-columns:repeat(2,1fr);gap:12px;max-height:calc(100vh - 280px);overflow-y:auto">
    ${cols.map(col=>`<div>
      <table class="tbl"><thead><tr><th>#</th><th>Product</th><th>Buy</th><th>Sell</th><th>Risk</th><th>Own</th><th></th></tr></thead><tbody>
      ${col.map(({item:pr,idx})=>{
        const buy=calcBuy(c,pr.n),sell=calcSell(c,pr.n);
        const own=p.cargo[pr.n]||0;
        const risk=pr.c==='Narcotics'?'<span style="color:var(--red)">HIGH</span>':'<span style="color:var(--yellow)">MEDIUM</span>';
        return`<tr>
          <td style="color:var(--cyan)">${idx+1}</td>
          <td class="illegal" style="font-size:11px">${pr.n}</td>
          <td style="font-size:11px">$${fmt(buy)}</td><td style="color:var(--green);font-size:11px">$${fmt(sell)}</td>
          <td style="font-size:11px">${risk}</td><td>${own}</td>
          <td><button class="btn btn-sm" onclick="buyProduct('${pr.n}',true)" ${p.cash<calcBuy(c,pr.n)?'disabled style="opacity:.4"':''}>B</button>
          ${own?`<button class="btn btn-sm btn-green" onclick="sellProduct('${pr.n}',true)">S</button>`:''}</td>
        </tr>`;
      }).join('')}
      </tbody></table></div>`).join('')}
    </div>
  </div>`;
}

function renderWeaponShop(){
  const p=G.player;
  return`<div class="animate-in">
    <div class="card-header" style="font-size:16px;margin-bottom:12px">⚔️ SHOP — Weapons & Ammo</div>
    <div class="card">
      <div class="card-header">WEAPONS</div>
      <div class="card-grid">
      ${WEAPONS.map((w,i)=>{
        const price=Math.round(w.cost*RF(0.8,1.4));
        return`<div class="card">
          <div style="color:var(--cyan);font-weight:600">${w.n}</div>
          <div style="color:var(--text2);font-size:11px;margin:4px 0">${w.desc}</div>
          <div style="font-size:11px">Dmg: <span style="color:var(--red)">${w.dmg}</span> | Acc: <span style="color:var(--cyan)">${w.acc}%</span> | Mag: ${w.mag} | Ammo: ${w.ammo}</div>
          <div style="margin-top:8px;display:flex;gap:8px;align-items:center">
            <span style="color:var(--green);font-weight:600">$${fmt(price)}</span>
            <button class="btn btn-sm" onclick="buyWeapon(${i},${price})" ${p.cash<price?'disabled':''}>Buy</button>
          </div>
        </div>`;
      }).join('')}
      </div>
    </div>
    <div class="card mt-2">
      <div class="card-header">AMMO</div>
      <div class="card-grid">
      ${AMMO_TYPES.map(t=>{
        const price=AMMO_PRICES[t]+R(-50,50);
        const qty=AMMO_QTY[t];
        const owned=p.ammo[t]||0;
        return`<div class="card">
          <div style="color:var(--yellow);font-weight:600">${t}</div>
          <div style="font-size:11px;color:var(--text2);margin:4px 0">${qty} rounds per pack</div>
          <div style="font-size:11px">You own: <span style="color:var(--cyan)">${owned}</span></div>
          <div style="margin-top:8px;display:flex;gap:8px;align-items:center">
            <span style="color:var(--green);font-weight:600">$${fmt(price)}</span>
            <button class="btn btn-sm" onclick="buyAmmo('${t}',${price},${qty})" ${p.cash<price?'disabled':''}>Buy</button>
          </div>
        </div>`;
      }).join('')}
      </div>
    </div>
    <div class="card mt-2">
      <div class="card-header">YOUR ARSENAL</div>
      ${p.weapons.map((w,i)=>{
        const eq=i===p.equipped;
        return`<div style="padding:6px 0;border-bottom:1px solid rgba(255,255,255,.05)">
          ${eq?'<span class="neon-green">[EQUIPPED]</span> ':''}
          <span style="color:var(--text)">${w.n}</span> — Dmg: ${Math.round(w.dmg*w.condition)} | Cond: ${Math.round(w.condition*100)}% | Ammo: ${w.currentAmmo}/${w.mag}
          ${!eq?`<button class="btn btn-sm" onclick="equipWeapon(${i})" style="margin-left:8px">Equip</button>`:''}
        </div>`;
      }).join('')}
    </div>
  </div>`;
}

function renderTravel(){
  const p=G.player,c=G.world[p.currentCity];
  const cities=G.world.map((ct,i)=>{
    if(i===p.currentCity)return null;
    const days=c.connections[i]||Math.max(1,Math.round(Math.sqrt((c.mx-ct.mx)**2+(c.my-ct.my)**2)/60));
    return{id:i,name:ct.name,region:ct.region,days,fuel:days*3,economy:ct.economy};
  }).filter(Boolean).sort((a,b)=>a.days-b.days);
  return`<div class="animate-in">
    <div class="card-header" style="font-size:16px;margin-bottom:12px">🗺️ TRAVEL — Select Destination</div>
    <div style="font-size:11px;color:var(--text2);margin-bottom:8px">Current: <span class="neon-green">${c.name}</span> | Fuel: ${p.fuel}/${p.fuelMax}</div>
    <div style="max-height:calc(100vh - 240px);overflow-y:auto">
    <table class="tbl"><thead><tr><th>#</th><th>City</th><th>Region</th><th>Days</th><th>Fuel</th><th>Economy</th><th></th></tr></thead><tbody>
    ${cities.map((ct,i)=>{
      const canTravel=p.fuel>=ct.fuel;
      return`<tr${!canTravel?' style="opacity:.5"':''}>
        <td style="color:var(--cyan)">${i+1}</td>
        <td>${ct.name}</td><td style="color:var(--text2)">${ct.region}</td>
        <td>${ct.days}d</td><td style="color:var(--red)">${ct.fuel}</td>
        <td style="color:var(--text2)">${ct.economy}</td>
        <td>${canTravel?`<button class="btn btn-sm btn-green" onclick="doTravel(${ct.id})">Go</button>`:'<span style="color:var(--red);font-size:10px">No fuel</span>'}</td>
      </tr>`;
    }).join('')}
    </tbody></table></div>
  </div>`;
}

function renderCrew(){
  const p=G.player;
  return`<div class="animate-in">
    <div class="card-header" style="font-size:16px;margin-bottom:12px">👥 CREW (${p.crew.length} members)</div>
    <div class="card-grid">
    ${p.crew.map((c,i)=>{
      const morale=c.morale>70?'var(--green)':c.morale>40?'var(--yellow)':'var(--red)';
      return`<div class="card">
        <div style="display:flex;justify-content:space-between">
          <div><span style="color:var(--cyan);font-weight:600">${c.name}</span><br><span style="color:var(--text2);font-size:11px">${c.role}</span></div>
          <div style="text-align:right;font-size:11px"><div>Skill: ${c.skill}</div><div>Salary: $${c.salary}/day</div></div>
        </div>
        <div style="font-size:11px;margin-top:6px">Morale: <span style="color:${morale}">${c.morale}%</span> | Loyalty: ${c.loyalty}% | Traits: ${c.traits.join(', ')}</div>
        <div style="font-size:11px">HP: ${c.hp}/${c.maxHp}</div>
      </div>`;
    }).join('')}
    </div>
    <button class="btn btn-green mt-2" onclick="hireCrew()">Hire Crew ($${fmt(200+R(0,200))})</button>
  </div>`;
}

function renderShip(){
  const p=G.player;
  return`<div class="animate-in">
    <div class="card-header" style="font-size:16px;margin-bottom:12px">🚢 SHIP — The Wanderer</div>
    <div class="card">
      <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:12px">
        <div><span class="stat-label">Cargo</span><div>${p.cargoMax} units</div></div>
        <div><span class="stat-label">Fuel</span><div>${p.fuelMax} capacity</div></div>
        <div><span class="stat-label">Speed</span><div>${p.speed}</div></div>
        <div><span class="stat-label">Armor</span><div>${p.armor}</div></div>
        <div><span class="stat-label">Hull</span><div>${p.hp}/${p.maxHp}</div></div>
      </div>
    </div>
    <div class="card-header mt-2">UPGRADES</div>
    <div class="card-grid">
    ${SHIP_UPGRADES.map((u,i)=>{
      const owned=p.upgrades[u.stat];
      return`<div class="card">
        <div style="color:var(--cyan);font-weight:600">${u.n}</div>
        <div style="font-size:11px;color:var(--text2);margin:4px 0">${u.desc}</div>
        <div style="display:flex;gap:8px;align-items:center;margin-top:6px">
          <span style="color:var(--green)">$${fmt(u.cost)}</span>
          ${owned?'<span class="neon-green">OWNED</span>':
            `<button class="btn btn-sm" onclick="buyUpgrade(${i})" ${p.cash<u.cost?'disabled style="opacity:.5"':''}>Buy</button>`}
        </div>
      </div>`;
    }).join('')}
    </div>
    <div class="card mt-2">
      <div class="card-header">REFUEL</div>
      <div style="font-size:12px">Fuel: ${p.fuel}/${p.fuelMax} - Price: $${fmt(G.world[p.currentCity].fuel||40)}/unit</div>
      <button class="btn btn-sm btn-cyan mt-1" onclick="refuelShip()" ${p.fuel>=p.fuelMax?'disabled style="opacity:.5"':''}>Refuel</button>
    </div>
    <div class="card mt-2">
      <div class="card-header">REPAIR</div>
      <div style="font-size:12px">Hull: ${p.hp}/${p.maxHp} — Repair cost: $${fmt(Math.round((p.maxHp-p.hp)*2))}</div>
      <button class="btn btn-sm btn-green mt-1" onclick="repairShip()" ${p.hp>=p.maxHp?'disabled style="opacity:.5"':''}>Repair</button>
    </div>
  </div>`;
}

function renderInventory(){
  const p=G.player;
  const cargo=Object.entries(p.cargo).filter(([_,q])=>q>0);
  return`<div class="animate-in">
    <div class="card-header" style="font-size:16px;margin-bottom:12px">🎒 INVENTORY</div>
    <div class="card">
      <div class="card-header">CARGO (${cargo.reduce((a,[_,q])=>a+q,0)}/${p.cargoMax})</div>
      ${cargo.length?`<table class="tbl"><thead><tr><th>Product</th><th>Qty</th><th>Legal</th><th></th></tr></thead><tbody>
      ${cargo.map(([name,qty])=>{
        const pr=PRODUCTS.find(x=>x.n===name);
        return`<tr><td>${name}</td><td>${qty}</td>
          <td>${pr&&pr.leg?'<span class="tag tag-legal">Legal</span>':'<span class="tag tag-illegal">Illegal</span>'}</td>
          <td><button class="btn btn-sm btn-red" onclick="dropCargo('${name}')">Drop</button></td></tr>`;
      }).join('')}
      </tbody></table>`:'<div style="color:var(--text3);padding:12px">Empty cargo hold</div>'}
    </div>
    <div class="card mt-2">
      <div class="card-header">WEAPONS</div>
      ${p.weapons.map((w,i)=>{
        const eq=i===p.equipped;
        return`<div style="padding:4px 0">${eq?'<span class="neon-green">[E]</span> ':''}${w.n} — Dmg: ${Math.round(w.dmg*w.condition)} | Ammo: ${w.currentAmmo}/${w.mag} | Cond: ${Math.round(w.condition*100)}%</div>`;
      }).join('')}
    </div>
    <div class="card mt-2">
      <div class="card-header">AMMO</div>
      ${Object.entries(p.ammo).filter(([_,q])=>q>0).map(([t,q])=>`<div>${t}: ${q} rounds</div>`).join('')||'<div style="color:var(--text3)">No ammunition</div>'}
    </div>
  </div>`;
}

function renderBank(){
  const p=G.player;
  const debtPct=(p.bankDebt/BANKRUPTCY_DEBT)*100;
  const dangerLevel=p.bankDebt>=8000?'var(--red)':p.bankDebt>=5000?'var(--yellow)':'var(--text2)';
  const availableLoan=LOAN_MAX-p.bankDebt;
  return`<div class="animate-in">
    <div class="card-header" style="font-size:16px;margin-bottom:12px">🏦 BANK</div>
    ${p.bankDebt>=5000?`<div class="card" style="border-color:var(--red)"><div style="color:var(--red);font-weight:600">${p.bankDebt>=8000?'⚠ DANGER: Debt over $8,000 = GAME OVER!':'⚠ Warning: High debt level! Interest compounds quickly!'}</div></div>`:''}
    <div class="card-grid">
      <div class="card">
        <div class="card-header">ACCOUNT</div>
        <div style="margin:8px 0"><span class="stat-label">Balance</span><div class="neon-green" style="font-size:18px">$${fmt(p.bankBalance)}</div></div>
        <div style="margin:8px 0"><span class="stat-label">Debt</span><div class="neon-red" style="font-size:18px">$${fmt(p.bankDebt)} / $${fmt(LOAN_MAX)}</div></div>
        <div style="font-size:11px;color:var(--text2)">Interest: <span style="color:var(--yellow)">${(p.interestRate*100).toFixed(1)}%</span> (charged every 3-4 days)</div>
        <div style="font-size:11px;color:var(--text2)">Available loan: <span style="color:var(--cyan)">$${fmt(availableLoan)}</span></div>
        <div style="margin-top:12px;display:flex;gap:8px;flex-wrap:wrap">
          <button class="btn btn-sm" onclick="bankDeposit()">Deposit</button>
          <button class="btn btn-sm" onclick="bankWithdraw()">Withdraw</button>
          <button class="btn btn-sm btn-red" onclick="bankLoan()" ${availableLoan<=0?'disabled':''}>Take Loan</button>
          <button class="btn btn-sm btn-green" onclick="bankRepay()" ${p.bankDebt<=0?'disabled':''}>Repay Loan</button>
        </div>
      </div>
      <div class="card">
        <div class="card-header">DEATH THRESHOLD</div>
        <div style="font-size:11px;color:var(--text2);margin-bottom:8px">If debt reaches $${fmt(BANKRUPTCY_DEBT)}, you're dead!</div>
        <div class="bar bar-red" style="width:100%"><div class="bar-fill" style="width:${Math.min(100,debtPct)}%"></div></div>
        <div style="font-size:11px;margin-top:4px">$${fmt(p.bankDebt)} / $${fmt(BANKRUPTCY_DEBT)}</div>
      </div>
    </div>
    <div class="card mt-2">
      <div class="card-header">INVESTMENTS</div>
      <div class="card-grid">
      ${INVESTMENT_OPTIONS.map((inv,i)=>{
        const riskColor=inv.risk==='low'?'var(--green)':inv.risk==='medium'?'var(--yellow)':'var(--red)';
        return`<div class="card">
          <div style="color:var(--cyan);font-weight:600">${inv.n}</div>
          <div style="font-size:11px;color:var(--text2);margin:4px 0">${inv.desc}</div>
          <div style="font-size:11px">Risk: <span style="color:${riskColor}">${inv.risk}</span> | Min: $${fmt(inv.min)} | Return: ~${(inv.ret*100).toFixed(0)}%/mo</div>
          <button class="btn btn-sm mt-1" onclick="bankInvest(${i})" ${p.cash<inv.min?'disabled style="opacity:.5"':''}>Invest</button>
        </div>`;
      }).join('')}
      </div>
    </div>
  </div>`;
}

function renderWarehouse(){
  const p=G.player;
  const c=G.world[p.currentCity];
  const wh=p.warehouses[p.currentCity];
  return`<div class="animate-in">
    <div class="card-header" style="font-size:16px;margin-bottom:12px">📦 WAREHOUSE — ${c.name}</div>
    ${wh?`<div class="card">
      <div style="display:flex;justify-content:space-between;margin-bottom:8px">
        <div>Capacity: ${Object.values(wh.goods).reduce((a,b)=>a+b,0)}/${wh.capacity}</div>
        <div>Security: ${'★'.repeat(wh.security)}</div>
      </div>
      <div class="bar bar-cyan" style="width:100%;margin-bottom:12px"><div class="bar-fill" style="width:${(Object.values(wh.goods).reduce((a,b)=>a+b,0)/wh.capacity)*100}%"></div></div>
      ${Object.entries(wh.goods).map(([name,qty])=>`
        <div style="display:flex;justify-content:space-between;padding:4px 0;border-bottom:1px solid rgba(255,255,255,.03)">
          <span>${name}</span>
          <div><button class="btn btn-sm" onclick="whRetrieve('${name}')">Retrieve</button> <span style="color:var(--cyan)">${qty}</span></div>
        </div>`).join('')}
      <div class="mt-2">
        <div class="stat-label mb-1">STORE FROM CARGO</div>
        ${Object.entries(p.cargo).filter(([_,q])=>q>0).map(([name])=>`
          <button class="btn btn-sm" onclick="whStore('${name}')" style="margin:2px">Store ${name}</button>`).join('')}
      </div>
    </div>`:`<div class="card"><div style="color:var(--text2)">No warehouse in this city.</div>
      <button class="btn btn-green mt-2" onclick="buyWarehouse()">Buy Warehouse ($${fmt(3000+R(0,2000))})</button></div>`}
  </div>`;
}

function renderNews(){
  return`<div class="animate-in">
    <div class="card-header" style="font-size:16px;margin-bottom:12px">📰 THE NARCO LIFE TIMES</div>
    <div style="text-align:center;color:var(--text2);font-size:11px;margin-bottom:12px">Day ${G.player.day} — Edition ${G.player.week}</div>
    ${G.news.map(a=>`<div class="card">
      <div style="color:var(--yellow);font-weight:600;margin-bottom:4px">${a.headline}</div>
      <div style="color:var(--text2);font-size:11px;font-style:italic">${a.impact}</div>
      <div style="font-size:10px;color:var(--text3);margin-top:4px">${a.category.toUpperCase()}</div>
    </div>`).join('')}
  </div>`;
}

function renderSkills(){
  const p=G.player;
  const skills=Object.entries(p.skills);
  const names={neg:'Negotiation',intim:'Intimidation',smug:'Smuggling',nav:'Navigation',eng:'Engineering',lead:'Leadership',combat:'Combat',business:'Business',stealth:'Stealth',luck:'Luck'};
  const colors={neg:'var(--green)',intim:'var(--red)',smug:'var(--yellow)',nav:'var(--cyan)',eng:'var(--purple)',lead:'var(--cyan)',combat:'var(--red)',business:'var(--green)',stealth:'var(--text2)',luck:'var(--yellow)'};
  return`<div class="animate-in">
    <div class="card-header" style="font-size:16px;margin-bottom:12px">📊 SKILLS</div>
    <div class="card">
    ${skills.map(([k,v])=>
      `<div style="display:flex;align-items:center;gap:12px;padding:6px 0;border-bottom:1px solid rgba(255,255,255,.03)">
        <span style="width:120px;font-size:12px">${names[k]}</span>
        <div class="bar" style="flex:1"><div class="bar-fill" style="width:${v}%;background:${colors[k]}"></div></div>
        <span style="width:30px;text-align:right;color:${colors[k]}">${v}</span>
      </div>`
    ).join('')}
    </div>
  </div>`;
}

function renderCharacter(){
  const p=G.player;
  return`<div class="animate-in">
    <div class="card-header" style="font-size:16px;margin-bottom:12px">👤 CHARACTER SHEET</div>
    <div class="card-grid">
      <div class="card">
        <div class="card-header">INFO</div>
        <div><span class="stat-label">Name</span><div class="neon" style="font-size:16px">${p.name}</div></div>
        <div class="mt-1"><span class="stat-label">Background</span><div>${p.background||'Unknown'}</div></div>
        <div class="mt-1"><span class="stat-label">Difficulty</span><div>${p.diff.toUpperCase()}</div></div>
      </div>
      <div class="card">
        <div class="card-header">STATS</div>
        ${Object.entries(p.charStats).map(([k,v])=>`
          <div style="display:flex;justify-content:space-between;padding:3px 0">
            <span style="text-transform:capitalize">${k}</span>
            <span style="color:var(--cyan)">${v}</span>
          </div>`).join('')}
      </div>
      <div class="card">
        <div class="card-header">PERKS</div>
        ${p.perks.length?p.perks.map(pr=>`<div style="padding:2px 0">✦ ${pr}</div>`).join(''):'<div style="color:var(--text3)">None</div>'}
      </div>
      <div class="card">
        <div class="card-header">STATISTICS</div>
        <div style="font-size:11px">Total Trades: ${p.totalTrades}</div>
        <div style="font-size:11px">Total Profit: $${fmt(p.totalProfit)}</div>
        <div style="font-size:11px">Crimes: ${p.crimes}</div>
        <div style="font-size:11px">Cities Visited: ${p.citiesVisited.size}</div>
        <div style="font-size:11px">Kills: ${p.totalKills}</div>
      </div>
    </div>
  </div>`;
}

function renderFactions(){
  return`<div class="animate-in">
    <div class="card-header" style="font-size:16px;margin-bottom:12px">🤝 FACTIONS</div>
    <div class="card-grid">
    ${FACTIONS.map(f=>`
      <div class="card">
        <div style="color:${f.c};font-weight:600;font-size:14px">${f.n}</div>
        <div style="font-size:11px;color:var(--text2);margin:4px 0">Type: ${f.t}</div>
        <div style="font-size:11px">Reputation: <span style="color:var(--cyan)">Neutral</span></div>
      </div>`).join('')}
    </div>
  </div>`;
}

function renderCrimes(){
  const p=G.player;
  const wanted=getWantedStatus();
  const minigameInfo={
    'Smuggling':{icon:'📦',desc:'Navigate past checkpoints',skill:'smug'},
    'Drug Trafficking':{icon:'💊',desc:'Mix chemicals at the right time',skill:'stealth'},
    'Piracy':{icon:'🏴‍☠️',desc:'Board and raid enemy vessels',skill:'combat'},
    'Weapons Trafficking':{icon:'🔫',desc:'Crack the weapons safe',skill:'eng'},
    'Counterfeiting':{icon:'💵',desc:'Match the counterfeit pattern',skill:'business'},
    'Bribery':{icon:'🤝',desc:'Convince the official',skill:'neg'},
    'Extortion':{icon:'😈',desc:'Intimidate the merchant',skill:'intim'},
    'Armed Robbery':{icon:'🔫',desc:'Quick draw reflex test',skill:'combat'},
    'Cargo Theft':{icon:'📦',desc:'Sneak past the guards',skill:'stealth'},
    'Identity Fraud':{icon:'🪪',desc:'Forge identity documents',skill:'business'},
    'Money Laundering':{icon:'💰',desc:'Sort money through accounts',skill:'business'},
    'Black Market Dealing':{icon:'🏴',desc:'Haggle for the best price',skill:'neg'},
    'Murder':{icon:'💀',desc:'Take out the target',skill:'combat'},
  };
  return`<div class="animate-in">
    <div class="card-header" style="font-size:16px;margin-bottom:12px">🦹 CRIMES</div>
    <div style="font-size:11px;color:var(--text2);margin-bottom:12px">Each crime has a unique mini-game! Higher skills = easier gameplay. Heat rises fast!</div>
    ${wanted.level>=2?`<div class="card" style="border-color:var(--yellow)">
      <div style="font-size:11px;color:var(--yellow)">⭐ ${wanted.desc} | Bounty: $${fmt(wanted.bounty)}</div>
      ${wanted.warrants.length?`<div style="font-size:10px;color:var(--text2);margin-top:4px">Warrants: ${wanted.warrants.join(', ')}</div>`:''}
    </div>`:''}
    <div class="card-grid">
    ${CRIME_TYPES.map(cr=>{
      const mg=minigameInfo[cr.n]||{icon:'🦹',desc:'Commit crime',skill:'stealth'};
      const skillVal=p.skills[mg.skill]||0;
      const difficulty=Math.max(1,Math.round(5-skillVal/20));
      return`<div class="card">
        <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px">
          <span style="font-size:20px">${mg.icon}</span>
          <div>
            <div style="color:var(--red);font-weight:600;font-size:13px">${cr.n}</div>
            <div style="font-size:10px;color:var(--text2)">${mg.desc}</div>
          </div>
        </div>
        <div style="font-size:10px;color:var(--text2);margin:4px 0">Heat: +${cr.heat} | Bounty: $${fmt(cr.bounty)} | Severity: ${'●'.repeat(cr.severity)}${'○'.repeat(5-cr.severity)}</div>
        <div style="font-size:10px;color:var(--cyan)">Skill: ${mg.skill.toUpperCase()} (${skillVal}) | Difficulty: ${'★'.repeat(difficulty)}${'☆'.repeat(5-difficulty)}</div>
        <div style="font-size:9px;color:var(--text3);margin:4px 0">${Object.entries(cr.rep).map(([k,v])=>`${k}:${v>0?'+':''}${v}`).join(' | ')}</div>
        <button class="btn btn-sm btn-red" onclick="commitCrimeAndRefresh('${cr.n}')" style="margin-top:6px">🎮 Play Mini-Game</button>
      </div>`;
    }).join('')}
    </div>
  </div>`;
}

function commitCrimeAndRefresh(type){
  // Start mini-game instead of instant result
  startCrimeMinigame(type);
}

function renderCombat(){
  const cb=G.combat;if(!cb)return'<div>No combat</div>';
  const p=G.player;
  const w=p.weapons[p.equipped]||null;
  return`<div class="animate-in">
    <div class="card" style="border-color:var(--red)">
      <div class="card-header neon-red" style="font-size:18px">⚔️ COMBAT</div>
      <div style="margin:12px 0">
        <span class="stat-label">YOUR HP</span>
        <div class="bar bar-green" style="width:200px"><div class="bar-fill" style="width:${(p.hp/p.maxHp)*100}%"></div></div>
        <span style="font-size:11px;margin-left:8px">${p.hp}/${p.maxHp}</span>
      </div>
      <div style="font-size:11px;color:var(--text2)">Weapon: ${w?w.n:'Fists'} | Ammo: ${w?w.currentAmmo:0}</div>
      <div class="divider"></div>
      <div class="card-header" style="font-size:13px">ENEMIES</div>
      ${cb.enemies.map((e,i)=>`<div class="combat-enemy" style="opacity:${e.dead?.5:1}">
        <div style="display:flex;justify-content:space-between">
          <span>${e.dead?'💀 ':''} ${e.n}</span>
          <span>${e.dead?'DEAD':e.hp+'/'+e.maxHp+' HP'}</span>
        </div>
        <div class="bar bar-red" style="width:100%;margin-top:4px"><div class="bar-fill" style="width:${(e.hp/e.maxHp)*100}%"></div></div>
      </div>`).join('')}
      <div class="divider"></div>
      <div class="card-header" style="font-size:13px">BATTLE LOG</div>
      <div class="combat-log">${cb.log.slice(-8).map(l=>`<div class="${l.type}">${l.msg}</div>`).join('')}</div>
      <div class="divider"></div>
      ${cb.over?`<div style="text-align:center"><button class="btn btn-green" onclick="endCombat()">Continue</button></div>`:
        `<div style="display:flex;gap:8px;flex-wrap:wrap">
          <button class="btn" onclick="combatAction('attack')">⚔️ Attack</button>
          <button class="btn btn-yellow" onclick="combatAction('defend')">🛡️ Defend</button>
          <button class="btn btn-red" onclick="combatAction('flee')">🏃 Flee</button>
        </div>`}
    </div>
  </div>`;
}

function renderQTE(){
  return`<div class="animate-in">
    <div class="card" style="border-color:var(--red)">
      <div class="card-header neon-red" style="font-size:18px">🚨 POLICE ENCOUNTER!</div>
      <div style="font-size:11px;color:var(--red);margin-bottom:8px">⚠ Use your weapon wisely! Shooting increases your wanted level!</div>
      <div id="qte-content"></div>
    </div>
  </div>`;
}

function renderEvent(){
  const ev=G.currentEvent;
  if(!ev)return'<div>No event</div>';
  return`<div class="animate-in">
    <div class="card" style="border-color:var(--yellow)">
      <div class="card-header" style="font-size:18px;color:var(--yellow)">⚔️ ${ev.t}</div>
      <div style="margin:12px 0;color:var(--text)">${ev.d}</div>
      <div class="divider"></div>
      ${ev.ch.map((ch,i)=>`<button class="btn" style="margin:4px;display:block;width:100%;text-align:left" onclick="resolveEvent(${i})">${ch}</button>`).join('')}
      <div id="event-result" class="mt-2"></div>
    </div>
  </div>`;
}

function renderGameOver(){
  return`<div class="animate-in" style="text-align:center;padding:60px">
    <div class="neon-red title-font" style="font-size:48px;margin-bottom:16px">GAME OVER</div>
    <div style="color:var(--text2);font-size:14px;margin-bottom:24px">${G.deathReason||'You have fallen.'}</div>
    <div style="color:var(--text3);font-size:12px;margin-bottom:24px">
      Survived: ${G.player.day} days | Profit: $${fmt(G.player.totalProfit)} | Trades: ${G.player.totalTrades}
    </div>
    <button class="btn" onclick="location.reload()">NEW GAME</button>
  </div>`;
}

// ═══════════════════════════════════════════════════════════════
// MODAL / HELP
// ═══════════════════════════════════════════════════════════════
G.openModal=function(html){$('modal-inner').innerHTML=html;$('modal').classList.add('show')};
G.closeModal=function(){$('modal').classList.remove('show')};

G.showHelp=function(){
  G.openModal(`
    <div class="modal-title">HOW TO PLAY — NARCO LIFE</div>
    <div style="color:var(--text2);font-size:12px;line-height:1.8">
      <div class="neon" style="font-size:14px;margin-bottom:8px">OBJECTIVE</div>
      <div>Buy low, sell high. Navigate 25+ cities, trade legal and illegal goods, build your empire.</div>
      <div class="neon mt-2" style="font-size:14px;margin-bottom:8px">CONTROLS</div>
      <div>• Use the sidebar to navigate screens</div>
      <div>• Buy/Sell products at the Market or Black Market</div>
      <div>• Travel between cities (costs fuel and days)</div>
      <div>• Equip weapons and buy ammo for combat</div>
      <div>• Build warehouses to store goods</div>
      <div>• Commit crimes for quick cash (but watch your Heat!)</div>
      <div class="neon mt-2" style="font-size:14px;margin-bottom:8px">BANKING</div>
      <div>• Loans capped at $10,000 — interest scales with debt</div>
      <div>• Interest charged every 3-4 days</div>
      <div>• Debt over $8,000 = GAME OVER!</div>
      <div class="neon-red mt-2" style="font-size:14px;margin-bottom:8px">WARNING</div>
      <div>• Carrying illegal goods raises Heat</div>
      <div>• High heat = police encounters, bounty hunters</div>
      <div>• Ammo is extremely expensive!</div>
      <div>• No shooting during police encounters!</div>
    </div>
    <button class="btn mt-2" onclick="G.closeModal()">Got it!</button>
  `);
};

// ═══════════════════════════════════════════════════════════════
// NEW GAME FLOW
// ═══════════════════════════════════════════════════════════════
// ─── VISUAL CHARACTER CREATOR ──────────────────────────────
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
    // Apply background bonuses to displayed stats
    if(state.bg!==null&&state.bg!==undefined){
      const bg=BACKGROUNDS[state.bg];
      const baseStats={trade:10,travel:10,attack:10,defense:10};
      Object.entries(bg.stats).forEach(([k,v])=>{baseStats[k]=clamp(baseStats[k]+v,1,40)});
      state.stats=baseStats;
    }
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
  
  // Background already applied during stats step; apply to player
  // (no double-application needed)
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

G.newGame=function(){
  const name=prompt('Enter your trader name:','Shadow')||'Shadow';
  const bg=pick(BACKGROUNDS);
  const diff=prompt('Difficulty (easy/normal/hard/ironman):','normal')||'normal';

  G.player=createPlayer(name,diff in DIFFICULTY?diff:'normal');
  G.player.background=bg.n;

  // Apply background stats
  Object.entries(bg.stats).forEach(([k,v])=>{G.player.charStats[k]+=v});
  const cs=G.player.charStats;
  G.player.skills.neg+=Math.round(cs.trade/3);
  G.player.skills.business+=Math.round(cs.trade/3);
  G.player.skills.nav+=Math.round(cs.travel/2);
  G.player.skills.combat+=Math.round(cs.attack/2);
  G.player.skills.lead+=Math.round(cs.defense/3);
  // Apply starting money
  G.player.cash=Math.round(G.player.cash*bg.money);

  G.world=generateWorld();
  generateNews();

  document.getElementById('title-screen').style.display='none';
  $('top-bar').classList.remove('hidden');
  $('main').classList.remove('hidden');
  $('log-bar').classList.remove('hidden');
  updateTopBar();
  showScreen('city');
  addLog(`Welcome to the underworld, ${name}!`,'hit');
  addLog(`Background: ${bg.n} — ${bg.desc}`);
};

// ═══════════════════════════════════════════════════════════════
// INITIALIZATION
// ═══════════════════════════════════════════════════════════════
document.addEventListener('DOMContentLoaded',()=>{
  if(localStorage.getItem('narcolife_save')){
    document.querySelectorAll('.title-btn')[1].style.display='block';
  }
});
