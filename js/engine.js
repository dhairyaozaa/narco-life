// ═══════════════════════════════════════════════════════════════
// NARCO LIFE — Game Engine
// Game state, world generation, economy, combat, bank, crew
// ═══════════════════════════════════════════════════════════════

// ─── GAME STATE ───────────────────────────────────────────────
let G={
  screen:'title',player:null,world:null,combat:null,
  logs:[],news:[],priceFx:[],events:[],
  marketFilter:'All',marketSort:'buy',marketSearch:'',marketShowIllegal:false,
  currentEvent:null,qteData:null,deathReason:'',
  travelEvents:[],smuggler:null,
};

// ─── PLAYER CREATION ──────────────────────────────────────────
function createPlayer(name,diff='normal'){
  const d=DIFFICULTY[diff];
  return{
    name,diff,cash:d.money,day:1,week:1,month:1,year:1,
    heat:0,wanted:0,totalProfit:0,totalTrades:0,totalKills:0,
    alive:true,bankDebt:0,bankBalance:0,interestRate:0.05,
    currentCity:0,citiesVisited:new Set(),
    // Ship
    cargoMax:d.cargo,fuelMax:d.fuel,fuel:d.fuel,hp:100,maxHp:100,
    armor:10,speed:3,radar:0,autorepair:0,hiddenCap:0,medbay:0,moraleBonus:0,
    upgrades:{},
    // Inventory
    cargo:{},cargoCostBasis:{},ammo:{'9mm':8,'.45 ACP':0},
    weapons:[{...WEAPONS[0],currentAmmo:4,condition:1}],equipped:0,
    // Skills (matching Python PlayerSkills)
    skills:{neg:10,intim:5,smug:5,nav:15,eng:5,lead:10,combat:5,business:10,stealth:5,luck:5},
    // Crew
    crew:generateCrew(2),
    // Warehouses
    warehouses:{},
    // Investments (separate from upgrades)
    investments:{},
    // Reputation
    rep:{citizens:0,police:0,gov:0,pirates:0,merchants:0},
    // Character
    charStats:{trade:10,travel:10,attack:10,defense:10},
    background:null,perks:[],
    // Crime/mission tracking
    crimes:0,activeMissions:[],
    // Loan tracking (matches Python)
    lastLoanPaymentDay:0,
  };
}

function generateCrew(n){
  const c=[];
  for(let i=0;i<n;i++){
    c.push({name:pick(CREW_FIRST)+' '+pick(CREW_LAST),role:pick(CREW_ROLES),
      skill:R(20,70),morale:R(40,80),salary:R(5,25),loyalty:R(30,70),
      exp:R(0,50),traits:[pick(CREW_TRAITS),pick(CREW_TRAITS)],hp:100,maxHp:100});
  }
  return c;
}

// ─── ECONOMY PRICING BONUSES ──────────────────────────────
// Maps economy types to product categories that are cheap there
const ECONOMY_BONUSES={
  'Port City':['Food','Energy'],
  'Industrial Hub':['Construction','Industrial'],
  'Agrarian Town':['Food','Agriculture'],
  'Mining Town':['Construction','Energy'],
  'Tech Center':['Technology','Industrial'],
  'Luxury Resort':['Luxury','Food'],
  "Smuggler's Den":['Narcotics','Black Market','Military'],
  'Military Outpost':['Military','Industrial'],
  'Financial Center':['Luxury','Technology'],
  'Frontier Town':['Agriculture','Construction'],
};

// ─── WORLD GENERATION ─────────────────────────────────────────
function generateWorld(){
  const num=R(20,30);
  const cities=[];
  const usedNames=new Set();
  for(let i=0;i<num;i++){
    let name;
    do{ name=pick(CITY_PRE)+pick(CITY_SUF); }while(usedNames.has(name));
    usedNames.add(name);
    const econ=pick(ECONOMY_TYPES);
    const pop=R(1000,500000);
    const wealth=RF(0,1);
    const crime=RF(0,1);
    const police=RF(0.3,1);
    const port=R(1,5);
    const fuel=R(15,80);
    const tax=RF(0.02,0.25);
    // Golden angle distribution for map positions
    const angle=i*2.399963;
    const r=Math.sqrt(i/num)*400;
    const mx=Math.round(400+r*Math.cos(angle));
    const my=Math.round(250+r*Math.sin(angle));
    // Generate prices for all products — differentiated by economy type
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
      // Initialize supply/demand tracking
      city.supply[p.n]=supplyMod;
      city.demand[p.n]=demandMod;
    });
    cities.push({id:i,name,region:pick(REGIONS),backstory:pick(CITY_BACK),
      economy:econ,pop,wealth,crime,police,port,fuel,tax,
      mx:clamp(mx,50,750),my:clamp(my,30,470),
      prices,connections:{},events:[],productionBonuses:{},supply:{},demand:{}});
  }
  // Connect nearby cities
  for(let i=0;i<num;i++){
    const dists=cities.map((c,j)=>{
      if(i===j)return null;
      const dx=cities[i].mx-c.mx,cy=cities[i].my-c.my;
      const d=Math.sqrt(dx*dx+cy*cy);
      return{j,d,days:Math.max(1,Math.round(d/60)+R(0,1))};
    }).filter(Boolean).sort((a,b)=>a.d-b.d);
    const nc=R(2,Math.min(3,dists.length));
    for(let k=0;k<nc;k++){
      const t=dists[k].j;
      if(!(t in cities[i].connections)){
        cities[i].connections[t]=dists[k].days;
        cities[t].connections[i]=dists[k].days;
      }
    }
  }
  // Ensure all cities are reachable
  const visited=new Set([0]);
  const queue=[...Object.keys(cities[0].connections).map(Number)];
  while(queue.length){
    const c=queue.shift();
    if(visited.has(c))continue;
    visited.add(c);
    Object.keys(cities[c].connections).map(Number).forEach(n=>{if(!visited.has(n))queue.push(n)});
  }
  for(let i=0;i<num;i++){
    if(!visited.has(i)){
      let best=-1,bd=Infinity;
      visited.forEach(v=>{
        const dx=cities[i].mx-cities[v].mx,dy=cities[i].my-cities[v].my;
        const d=Math.sqrt(dx*dx+dy*dy);
        if(d<bd){bd=d;best=v}
      });
      if(best>=0){
        const days=Math.max(1,Math.round(bd/60)+1);
        cities[i].connections[best]=days;
        cities[best].connections[i]=days;
        visited.add(i);
      }
    }
  }
  return cities;
}

// ─── ECONOMY ──────────────────────────────────────────────────
function calcBuy(city,pname){
  const base=city.prices[pname]||100;
  const tax=1+city.tax;
  const neg=1-(G.player.skills.neg/500);
  return Math.max(1,Math.round(base*tax*neg));
}
function calcSell(city,pname){
  const base=city.prices[pname]||100;
  const tax=1-(city.tax*0.5);
  const neg=1+(G.player.skills.neg/400);
  return Math.max(1,Math.round(base*tax*neg*0.75));
}
function updatePrices(weekly){
  G.world.forEach(city=>{
    PRODUCTS.forEach(p=>{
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
    });
  });
}

// ─── COMBAT SYSTEM ────────────────────────────────────────────
function spawnCombat(diff=1){
  const n=Math.random()<.2*diff?R(2,3):1;
  const enemies=[];
  for(let i=0;i<n;i++){
    const t=pick(ENEMIES.filter(e=>!e.boss||Math.random()<.1*diff));
    const s=0.8+RF(0,.4)*diff;
    enemies.push({...t,hp:Math.round(t.hp*s),maxHp:Math.round(t.hp*s),dead:false});
  }
  return{enemies,log:[],round:0,over:false,won:false};
}
function calcDmg(atk,acc,def,critCh=0.1,ap=0){
  if(Math.random()*100>acc)return{dmg:0,crit:false,desc:'MISS'};
  const base=atk*RF(0.8,1.2);
  const isCrit=Math.random()<critCh;
  const dmg=isCrit?Math.round(base*1.8):Math.round(base);
  // Armor pierce reduces effective armor (pistols have 0.05-0.15 AP)
  const effectiveArmor=def*(1.0-ap);
  const armRed=effectiveArmor*RF(0,0.5);
  const final=Math.max(1,Math.round(dmg-armRed));
  return{dmg:final,crit:isCrit,desc:isCrit?'CRITICAL HIT!':`Hit for ${final}`};
}

// ─── ANTI-FARMING: price impact from player trades ───────────
function applyTradePriceImpact(city,pname,qty,isBuy){
  // Large trades affect local prices (diminishing returns)
  const impact=Math.min(isBuy?25:20,qty*(isBuy?1.5:1));
  const mult=isBuy?(1+impact/100):(1-impact/100);
  city.prices[pname]=Math.max(1,Math.round(city.prices[pname]*mult));
  const msg=isBuy?`Large purchase drove up ${pname} prices`:`Large sale suppressed ${pname} prices`;
  addLog(msg+` by ${impact}%`,'miss');
}

// ─── BANKING (matches Python bank.py) ────────────────────────
function bankTakeLoan(amount){
  const p=G.player;
  if(amount<=0)return false;
  // Cap at LOAN_MAX
  if(p.bankDebt+amount>LOAN_MAX){
    amount=Math.max(0,LOAN_MAX-p.bankDebt);
    if(amount<=0)return false;
  }
  p.bankDebt+=amount;
  p.bankBalance+=amount;
  // Scaling interest: base 5% + 1.5% per $1000 of debt
  p.interestRate=0.05+(p.bankDebt/1000)*0.015;
  return true;
}
function bankRepayLoan(amount){
  const p=G.player;
  if(amount<=0)return false;
  const actual=Math.min(amount,p.bankDebt,p.bankBalance);
  if(actual<=0)return false;
  p.bankDebt-=actual;
  p.bankBalance-=actual;
  p.interestRate=0.05+(p.bankDebt/1000)*0.015;
  return actual>0;
}
function applyPeriodicInterest(){
  // 10-20% penalty on loan every 3-4 days (matches Python)
  const p=G.player;
  if(p.bankDebt>0){
    const penaltyPct=0.10+Math.random()*0.10;
    var penalty=Math.max(10,Math.round(p.bankDebt*penaltyPct));
    // Try to auto-pay from wallet first
    var autoPayment=Math.min(p.bankDebt,Math.min(p.cash,penalty));
    if(autoPayment>0){
      p.cash-=autoPayment;
      p.bankDebt-=autoPayment;
      var remaining=penalty-autoPayment;
    }else{var remaining=penalty}
    if(remaining>0){p.bankDebt+=remaining}
    // Recalculate scaling interest rate
    p.interestRate=0.05+(p.bankDebt/1000)*0.015;
    return penalty;
  }
  return 0;
}

// ─── HEAT SYSTEM ──────────────────────────────────────────────
function addHeat(amount){
  const p=G.player;
  if(!p)return;
  let adjusted=amount;
  // Teflon perk modifier
  if(p.perks.includes('Teflon'))adjusted=Math.round(adjusted*0.8);
  // Smuggler Instinct perk halves heat from illegal goods
  if(p.perks.includes('Smuggler Instinct'))adjusted=Math.round(adjusted*0.5);
  p.heat=clamp(p.heat+adjusted,0,100);
  p.wanted=Math.min(5,Math.floor(p.heat/20));
  // Update reputation with police based on heat
  if(amount>0){
    p.rep.police=Math.max(-100,p.rep.police-Math.round(amount/2));
  }else if(amount<0){
    p.rep.police=Math.min(100,p.rep.police+Math.round(Math.abs(amount)/3));
  }
}

// ─── ENFORCEMENT RESPONSES ─────────────────────────────────────
function getEnforcementResponse(){
  const p=G.player;
  if(!p||!G.world)return{roadblocks:false,inspections:false,bribeMult:1.0,bountyHunters:false,militaryPatrols:false,elitePursuit:false,desc:''};
  const city=G.world[p.currentCity];
  const response={
    roadblocks:false,inspections:false,bribeMult:1.0,
    bountyHunters:false,militaryPatrols:false,elitePursuit:false,
    desc:''
  };
  if(p.heat>=20){response.inspections=true;response.bribeMult=1.5}
  if(p.heat>=40){response.roadblocks=true;response.bribeMult=2.0}
  if(p.heat>=50){response.bountyHunters=true}
  if(p.heat>=70){response.militaryPatrols=true;response.bribeMult=3.0}
  if(p.heat>=90){response.elitePursuit=true}
  // Police presence modifier
  if(city)response.bribeMult*=(0.5+city.police);
  // Build description
  const descs=[];
  if(response.inspections)descs.push('Cargo inspections active');
  if(response.roadblocks)descs.push('Roadblocks on major routes');
  if(response.bountyHunters)descs.push('Bounty hunters tracking you');
  if(response.militaryPatrols)descs.push('Military patrols deployed');
  if(response.elitePursuit)descs.push('ELITE PURSUIT TEAM ACTIVATED');
  response.desc=descs.join(' | ');
  return response;
}

// ─── WANTED SYSTEM ──────────────────────────────────────────────
function getWantedStatus(){
  const p=G.player;
  if(!p)return{level:0,bounty:0,warrants:[],banned:[],desc:''};
  const status={level:p.wanted,bounty:p.heat*10+p.crimes*100,warrants:[],banned:[],desc:''};
  if(p.wanted>=1)status.desc='Suspicious — locals watch you closely';
  if(p.wanted>=2)status.desc='Notorious — wanted in some areas';
  if(p.wanted>=3)status.desc='Dangerous — bounty hunters are looking';
  if(p.wanted>=4)status.desc='Most Wanted — military patrols hunt you';
  if(p.wanted>=5)status.desc='NATIONAL MANHUNT — nowhere is safe';
  // Generate warrants based on heat
  if(p.heat>=30)status.warrants.push('General contraband suspicion');
  if(p.heat>=50)status.warrants.push('Smuggling operations');
  if(p.heat>=70)status.warrants.push('Armed trafficking');
  if(p.wanted>=4)status.warrants.push('Felony charges pending');
  // City bans based on police rep
  if(p.rep.police<-30){
    const cities=G.world.filter(c=>c.police>0.7).slice(0,3);
    cities.forEach(c=>status.banned.push(c.name));
  }
  return status;
}

// ─── CRIME SYSTEM ─────────────────────────────────────────────
function commitCrime(type){
  const p=G.player;
  const crime=CRIME_TYPES.find(c=>c.n===type);
  if(!crime)return null;
  const success=Math.random()<0.5+p.skills.stealth*0.01;
  addHeat(crime.heat);
  if(success){
    const bounty=R(crime.bounty/2,crime.bounty);
    p.cash+=bounty;
    p.crimes++;
    return{success:true,money:bounty,heat:crime.heat};
  }else{
    p.wanted=Math.min(5,p.wanted+1);
    return{success:false,heat:crime.heat};
  }
}

// ─── NEWS GENERATION ──────────────────────────────────────────
function generateNews(){
  G.news=[];
  const products=['Coffee','Electronics','Steel','Diamonds','Rice','Gold','Cocaine','Cotton','Grain','Oil','Copper'];
  const fNames=['Merchant Guild','Buccaneers','Black Serpents','Crimson Tide','Night Owls','Dock Rats'];
  const n=R(4,6);
  for(let i=0;i<n;i++){
    const tmpl=pick(NEWS_TEMPLATES);
    const c=pick(G.world);
    const c2=pick(G.world.filter(x=>x.id!==c.id));
    const headline=tmpl.replace('{p}',pick(products)).replace('{c}',c.name).replace('{c2}',c2?c2.name:'').replace('{f}',pick(fNames)).replace('{f2}',pick(fNames));
    const impact=pick(['Watch for buying opportunities.','Smart traders will profit.','Supply chains disrupted.','Prices may spike in the area.','Act fast for best deals.']);
    G.news.push({headline,impact,category:pick(['economy','crime','politics','disaster'])});
  }
  // Apply price effects from news
  G.news.forEach(a=>{
    if(Math.random()<0.4){
      const c=pick(G.world);
      const pr=pick(products);
      if(pr in c.prices){
        const mult=a.category==='crime'?1.3:0.7;
        c.prices[pr]=Math.round(c.prices[pr]*mult);
      }
    }
  });
}

function showTravelAnimation(destName,days,onComplete){
  var overlay=document.createElement("div");
  overlay.id="travel-overlay";
  overlay.style.cssText="position:fixed;top:0;left:0;width:100%;height:100%;background:rgba(0,0,0,.85);z-index:9999;display:flex;flex-direction:column;align-items:center;justify-content:center;transition:opacity .5s";
  overlay.innerHTML='<div style="text-align:center;padding:40px">'
    +'<div style="font-size:32px;margin-bottom:16px">\u{1F5FA}\uFE0F</div>'
    +'<div class="neon" style="font-size:24px;margin-bottom:12px">TRAVELING...</div>'
    +'<div style="color:var(--text2);font-size:14px;margin-bottom:20px">En route to <span class="neon-green">'+destName+'</span></div>'
    +'<div style="color:var(--text3);font-size:12px;margin-bottom:16px">'+days+' day'+(days>1?"s":"")+' at sea</div>'
    +'<div class="bar" style="width:300px;height:8px;margin:0 auto"><div id="travel-progress" class="bar-fill" style="width:0%;background:linear-gradient(90deg,var(--cyan),var(--green));transition:width 2s"></div></div>'
    +'<div id="travel-log" style="color:var(--text3);font-size:11px;margin-top:16px">Departing...</div>'
    +"</div>";
  document.body.appendChild(overlay);
  var bar=document.getElementById("travel-progress");
  var logEl=document.getElementById("travel-log");
  var stages=["Navigating open waters...","Passing through trade routes...","Approaching destination...","Arriving..."];
  var step=0;
  bar.style.width="25%";
  if(logEl)logEl.textContent=stages[0];
  var interval=setInterval(function(){
    step++;
    if(step<4){bar.style.width=(step*25)+"%";if(logEl)logEl.textContent=stages[step-1]||"";}
    if(step>=5){clearInterval(interval);overlay.style.opacity="0";setTimeout(function(){overlay.remove();if(typeof onComplete==="function")onComplete();},500);}
  },500);
}

function refuelShip(){
  const p=G.player,c=G.world[p.currentCity];
  const fuelPrice=c.fuel||40;
  const maxFuel=p.fuelMax-p.fuel;
  if(maxFuel<=0){addLog("Fuel tank already full!","dmg");return}
  const amt=prompt("Refuel how many? (Max: "+maxFuel+", Price: $"+fuelPrice+"/unit)",""+maxFuel+");
  if(!amt)return;
  const units=Math.max(0,Math.min(maxFuel,Math.floor(Number(amt))));
  if(units<=0||isNaN(units))return;
  const cost=units*fuelPrice;
  if(p.cash<cost){addLog("Not enough cash!","dmg");return}
  p.cash-=cost;
  p.fuel+=units;
  addLog("Refueled "+units+" units for $"+fmt(cost),"hit");
  updateTopBar();showScreen("ship");
}
  const p=G.player,c=G.world[p.currentCity];
  const fuelPrice=c.fuel||40;
  const maxFuel=p.fuelMax-p.fuel;
  if(maxFuel<=0){addLog('Fuel tank already full!','dmg');return}
  const maxCost=maxFuel*fuelPrice;
  const amt=prompt('Refuel how many? (Max: '+maxFuel+', Price: $'+fuelPrice+'/unit)','+maxFuel+');
  if(!amt)return;
  const units=Math.max(0,Math.min(maxFuel,Math.floor(Number(amt))));
  if(units<=0||isNaN(units))return;
  const cost=units*fuelPrice;
  if(p.cash<cost){addLog('Not enough cash!','dmg');return}
  p.cash-=cost;
  p.fuel+=units;
  addLog('Refueled '+units+' units for $'+fmt(cost),'hit');
  updateTopBar();showScreen('ship');
}

// ─── SAVE / LOAD ──────────────────────────────────────────────
function saveGame(){
  try{
    // Deep copy to avoid shared references
    const playerData=JSON.parse(JSON.stringify(G.player));
    playerData.citiesVisited=Array.from(G.player.citiesVisited);
    const data={player:playerData,world:G.world,news:G.news,screen:G.screen};
    localStorage.setItem('narcolife_save',JSON.stringify(data));
    addLog('Game saved!','hit');
  }catch(e){addLog('Save failed: '+e.message,'dmg')}
}
function loadGame(){
  try{
    const raw=localStorage.getItem('narcolife_save');
    if(!raw){addLog('No save found','miss');return}
    const data=JSON.parse(raw);
    G.player=data.player;
    G.world=data.world;
    G.news=data.news||[];
    G.player.citiesVisited=new Set(G.player.citiesVisited);
    document.getElementById('title-screen').style.display='none';
    $('top-bar').classList.remove('hidden');
    $('main').classList.remove('hidden');
    $('log-bar').classList.remove('hidden');
    generateNews();
    updateTopBar();
    showScreen(data.screen||'city');
    addLog('Game loaded! Welcome back, '+G.player.name+'!','hit');
  }catch(e){addLog('Load failed: '+e.message,'dmg')}
}
