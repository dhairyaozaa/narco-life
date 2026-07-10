// ═══════════════════════════════════════════════════════════════
// NARCO LIFE — Game Actions
// All player actions, trading, combat, travel, banking, crew
// ═══════════════════════════════════════════════════════════════

// ─── DIRECT CRIME COMMIT (fallback for missing mini-game) ──
function commitCrimeDirect(type){
  const result=commitCrime(type);
  if(result){
    if(result.success){
      addLog(`Committed ${type}: +$${fmt(result.money)}`,'hit');
    }else{
      addLog(`Failed ${type}! Wanted level increased!`,'dmg');
    }
  }
  updateTopBar();
  showScreen('crimes');
}

// ─── TRADING ──────────────────────────────────────────────────
function buyProduct(name,illegal=false){
  const p=G.player,c=G.world[p.currentCity];
  const buy=calcBuy(c,name);
  if(p.cash<buy){addLog('Not enough cash!','dmg');return}
  const tc=Object.values(p.cargo).reduce((a,b)=>a+b,0);
  if(tc>=p.cargoMax){addLog('Cargo hold full!','dmg');return}
  p.cash-=buy;
  p.cargo[name]=(p.cargo[name]||0)+1;
  p.cargoCostBasis[name]=(p.cargoCostBasis[name]||0)+buy;
  p.totalTrades++;
  // Anti-farming: buying multiple units drives up price
  if(p.cargo[name]>=5)applyTradePriceImpact(c,name,p.cargo[name],true);
  if(illegal){addHeat(R(3,10))}
  var cb=p.cargoCostBasis[name]/(p.cargo[name]||1);
  addLog(`Bought ${name} for $${fmt(buy)} (cost: $${fmt(Math.round(cb))}/unit)`,illegal?'hit':'');
  updateTopBar();showScreen(illegal?'blackmarket':'market');
}

function sellProduct(name,illegal=false){
  const p=G.player,c=G.world[p.currentCity];
  if(!p.cargo[name]){addLog('None in cargo!','dmg');return}
  const sell=calcSell(c,name);
  var totalQty=p.cargo[name]||1;
  var costBasis=p.cargoCostBasis[name]||0;
  var costPerUnit=Math.round(costBasis/totalQty);
  var profit=sell-costPerUnit;
  p.cash+=sell;
  // Anti-farming: selling suppresses local price
  applyTradePriceImpact(c,name,1,false);
  p.cargo[name]--;
  p.cargoCostBasis[name]=Math.max(0,(p.cargoCostBasis[name]||0)-costPerUnit);
  if(p.cargo[name]===0){delete p.cargo[name];delete p.cargoCostBasis[name];}
  p.totalTrades++;
  if(profit>0)p.totalProfit+=profit;
  if(illegal)addHeat(R(2,6));
  if(profit>0){
    addLog(`Sold ${name} for $${fmt(sell)} (PROFIT: +$${fmt(profit)})`,'hit');
  }else if(profit<0){
    addLog(`Sold ${name} for $${fmt(sell)} (LOSS: -$${fmt(Math.abs(profit))})`,'dmg');
  }else{
    addLog(`Sold ${name} for $${fmt(sell)} (break-even)`,'hit');
  }
  updateTopBar();showScreen(illegal?'blackmarket':'market');
}

// ─── WEAPONS ──────────────────────────────────────────────────
function buyWeapon(idx,price){
  const p=G.player;
  if(p.cash<price){addLog('Not enough cash!','dmg');return}
  p.cash-=price;
  p.weapons.push({...WEAPONS[idx],currentAmmo:WEAPONS[idx].mag,condition:1});
  addLog(`Bought ${WEAPONS[idx].n}!`,'hit');
  updateTopBar();showScreen('weaponshop');
}

function buyAmmo(type,price,qty){
  const p=G.player;
  if(p.cash<price){addLog('Not enough cash!','dmg');return}
  p.cash-=price;
  p.ammo[type]=(p.ammo[type]||0)+qty;
  addLog(`Bought ${qty} ${type} rounds`,'hit');
  // Auto-reload compatible weapon
  const w=p.weapons[p.equipped];
  if(w&&w.ammo===type&&w.currentAmmo<w.mag){
    const need=w.mag-w.currentAmmo;
    const load=Math.min(need,p.ammo[type]);
    w.currentAmmo+=load;
    p.ammo[type]-=load;
  }
  updateTopBar();showScreen('weaponshop');
}

function equipWeapon(idx){
  G.player.equipped=idx;
  showScreen('weaponshop');
}

function reloadWeapon(){
  const p=G.player;
  const w=p.weapons[p.equipped];
  if(!w||w.currentAmmo>=w.mag)return;
  const need=w.mag-w.currentAmmo;
  const avail=p.ammo[w.ammo]||0;
  const load=Math.min(need,avail);
  w.currentAmmo+=load;
  p.ammo[w.ammo]-=load;
  addLog(`Loaded ${load} rounds into ${w.n}`,'');
}

// ─── SHIP UPGRADES ───────────────────────────────────────────
function buyUpgrade(idx){
  const p=G.player,u=SHIP_UPGRADES[idx];
  if(p.cash<u.cost){addLog('Not enough cash!','dmg');return}
  if(p.upgrades[u.stat]){addLog('Already owned!','dmg');return}
  p.cash-=u.cost;
  p.upgrades[u.stat]=u.val;
  // Apply upgrade effect
  if(u.stat==='cargo')p.cargoMax+=u.val;
  else if(u.stat==='fuel')p.fuelMax+=u.val;
  else if(u.stat==='speed')p.speed+=u.val;
  else if(u.stat==='armor')p.armor+=u.val;
  else if(u.stat==='hidden')p.hiddenCap+=u.val;
  else if(u.stat==='radar')p.radar+=u.val;
  else if(u.stat==='medbay')p.medbay+=u.val;
  else if(u.stat==='autorepair')p.autorepair+=u.val;
  else if(u.stat==='weapons')p.weapons[p.equipped].dmg+=u.val;
  addLog(`Installed ${u.n}!`,'hit');
  updateTopBar();showScreen('ship');
}

function repairShip(){
  const p=G.player;
  const cost=Math.round((p.maxHp-p.hp)*2);
  if(p.cash<cost){addLog('Not enough cash!','dmg');return}
  p.cash-=cost;
  p.hp=p.maxHp;
  addLog('Ship fully repaired!','hit');
  updateTopBar();showScreen('ship');
}

// ─── TRAVEL ───────────────────────────────────────────────────
let _smugglerChecked=false;

// Alias to G object for better encapsulation
function getSmugglerChecked(){return _smugglerChecked}
function setSmugglerChecked(v){_smugglerChecked=v}

function doTravel(destIdx){
  const p=G.player,c=G.world[p.currentCity],dest=G.world[destIdx];
  const days=c.connections[destIdx]||Math.max(1,Math.round(Math.sqrt((c.mx-dest.mx)**2+(c.my-dest.my)**2)/60));
  let fuelCost=days*3;
  // Road Warrior perk: -20% fuel cost
  if(p.perks.includes('Road Warrior'))fuelCost=Math.round(fuelCost*0.8);
  if(p.fuel<fuelCost){addLog('Not enough fuel!','dmg');return}
  p.fuel-=fuelCost;
  p.day+=days;
  p.currentCity=destIdx;
  p.citiesVisited.add(destIdx);
  // Reset smuggler check for new city
  _smugglerChecked=false;
  G.smuggler=null;
  // Heat decay during travel
  if(p.heat>0)p.heat=Math.max(0,p.heat-Math.round(days*1.5));
  addLog(`Traveled to ${dest.name} (${days} days, ${fuelCost} fuel)`,'');
  // Animation will call onComplete callback after it finishes
  showTravelAnimation(dest.name,days,function(){
    // Random encounter during travel
    const encounterRate=DIFFICULTY[p.diff]?.enc||0.3;
    if(Math.random()<encounterRate){
      const event=pick(TRAVEL_EVENTS);
      startTravelEvent(event);
      return;
    }
    // Generate new news occasionally
    if(R(1,7)===1)generateNews();
    updateTopBar();showScreen('city');
  });
}

function startTravelEvent(ev){
  G.currentEvent=ev;
  showScreen('event');
}

function resolveEvent(choiceIdx){
  const ev=G.currentEvent;
  if(!ev)return;
  const p=G.player;
  const outcome=ev.out[choiceIdx];
  const resultEl=document.getElementById('event-result');
  
  let resultText='';
  let resultType='hit';
  let combatTriggered=false;
  
  // Check for skill checks first
  if(outcome.skill){
    const skillVal=p.skills[outcome.skill]||0;
    const okChance=outcome.ok||0;
    if(Math.random()*100<skillVal+okChance){
      const combatFromOk=applyOutcome(outcome.ok_d);
      if(combatFromOk)combatTriggered=true;
      resultText+=`Skill check passed! `;
    }else{
      const combatFromFail=applyOutcome(outcome.fail_d);
      if(combatFromFail)combatTriggered=true;
      resultText+=`Skill check failed! `;
      resultType='dmg';
    }
  }
  
  // Process direct outcomes (non-skill)
  Object.entries(outcome).forEach(([key,val])=>{
    if(key==='skill'||key==='ok'||key==='ok_d'||key==='fail_d')return; // Skip skill-related
    switch(key){
      case 'dmg':
        const damage=R(val[0],val[1]);
        p.hp=Math.max(0,p.hp-damage);
        resultText+=`Took ${damage} hull damage! `;
        resultType='dmg';
        break;
      case 'fuel':
        const fuelLoss=R(val[0],val[1]);
        p.fuel=Math.max(0,p.fuel-fuelLoss);
        resultText+=`Lost ${fuelLoss} fuel. `;
        break;
      case 'money':
        const money=R(val[0],val[1]);
        p.cash+=money;
        resultText+=`$${fmt(money)} `;
        break;
      case 'combat':
        spawnCombat(val);
        combatTriggered=true;
        break;
      case 'conf':
        resultText+=`Confiscated cargo! `;
        const keys=Object.keys(p.cargo);
        if(keys.length){
          const item=pick(keys);
          delete p.cargo[item];
          resultText+=`${item} seized. `;
        }
        break;
      case 'heat':
        if(typeof val==='number')addHeat(val);
        else if(Array.isArray(val))addHeat(R(val[0],val[1]));
        break;
      case 'lose':
        const loss=Math.round(Object.values(p.cargo).reduce((a,b)=>a+b,0)*val);
        const cargoKeys=Object.keys(p.cargo);
        let lost=0;
        while(lost<loss&&cargoKeys.length){
          const item=pick(cargoKeys);
          if(p.cargo[item]>0){p.cargo[item]--;lost++;if(p.cargo[item]===0)delete p.cargo[item];}
          else cargoKeys.splice(cargoKeys.indexOf(item),1);
        }
        resultText+=`Lost ${lost} cargo! `;
        resultType='dmg';
        break;
      case 'cargo':
        const products=PRODUCTS.filter(pr=>pr.leg);
        const item=pick(products);
        const qty=R(1,5);
        p.cargo[item.n]=(p.cargo[item.n]||0)+qty;
        resultText+=`Found ${qty} ${item.n}! `;
        break;
      case 'time':
        p.day+=R(val[0],val[1]);
        resultText+=`Lost time. `;
        break;
    }
  });
  
  // If combat was triggered, go to combat screen
  if(combatTriggered){
    G.currentEvent=null;
    showScreen('combat');
    return;
  }
  
  if(resultEl){
    resultEl.innerHTML=`<div class="card" style="border-color:${resultType==='hit'?'var(--green)':'var(--red)'}">
      <div style="color:${resultType==='hit'?'var(--green)':'var(--red)'};font-weight:600">${resultText||'Nothing happened.'}</div>
      <button class="btn btn-sm mt-1" onclick="showScreen('city')">Continue</button>
    </div>`;
  }
  G.currentEvent=null;
  updateTopBar();
}

function applyOutcome(d){
  if(!d)return false;
  const p=G.player;
  let combatTriggered=false;
  if(d.dmg){const dmg=R(d.dmg[0],d.dmg[1]);p.hp=Math.max(0,p.hp-dmg)}
  if(d.fuel){p.fuel=Math.max(0,p.fuel-R(d.fuel[0],d.fuel[1]))}
  if(d.money){p.cash+=R(d.money[0],d.money[1])}
  if(d.combat){spawnCombat(d.combat);combatTriggered=true}
  if(d.conf){
    const keys=Object.keys(p.cargo);
    if(keys.length){const item=pick(keys);delete p.cargo[item]}
  }
  if(d.heat)addHeat(typeof d.heat==='number'?d.heat:R(d.heat[0],d.heat[1]));
  return combatTriggered;
}

// ─── COMBAT ───────────────────────────────────────────────────
function combatAction(action){
  const cb=G.combat;if(!cb)return;
  const p=G.player;
  const w=p.weapons[p.equipped]||null;
  
  if(action==='attack'){
    const target=cb.enemies.find(e=>!e.dead);
    if(target){
      // Use weapon with armor pierce
      const ap=w?(w.n==='Desert Eagle'?0.15:w.n==='9mm Pistol'?0.1:0.05):0;
      const result=calcDmg(w?w.dmg:5,w?w.acc:40,target.arm,ap);
      if(result.dmg>0){
        target.hp-=result.dmg;
        if(w&&w.currentAmmo>0)w.currentAmmo--;
        cb.log.push({msg:`You ${result.crit?'CRIT':'hit'} ${target.n} for ${result.dmg}!`,type:result.crit?'crit':'hit'});
        if(target.hp<=0){target.dead=true;cb.log.push({msg:`${target.n} defeated!`,type:'crit'});}
      }else{
        cb.log.push({msg:`You miss ${target.n}!`,type:'miss'});
      }
    }
  }else if(action==='defend'){
    cb.log.push({msg:'You take a defensive stance',type:'miss'});
    cb.defending=true;
  }else if(action==='flee'){
    if(Math.random()<0.5+p.skills.nav*0.01){
      cb.log.push({msg:'Escaped!',type:'hit'});
      endCombat(true);
      return;
    }
    cb.log.push({msg:'Failed to flee!',type:'dmg'});
  }
  
  // Check if all enemies dead
  if(cb.enemies.every(e=>e.dead)){
    const loot=cb.enemies.reduce((a,e)=>a+R(e.loot[0],e.loot[1]),0);
    p.cash+=loot;
    cb.log.push({msg:`Looted $${fmt(loot)}!`,type:'hit'});
    endCombat(true);
    return;
  }
  
  // Enemy turn
  cb.enemies.filter(e=>!e.dead).forEach(e=>{
    if(Math.random()*100<e.acc){
      let dmg=Math.max(1,e.dmg-R(0,p.armor*0.3));
      // Iron Will perk: -30% damage taken
      if(p.perks.includes('Iron Will'))dmg=Math.round(dmg*0.7);
      if(cb.defending)dmg=Math.round(dmg*0.5);
      p.hp-=dmg;
      cb.log.push({msg:`${e.n} hits you for ${dmg}!`,type:'dmg'});
    }else{
      cb.log.push({msg:`${e.n} misses!`,type:'miss'});
    }
  });
  
  cb.defending=false;
  
  // Check player death
  if(p.hp<=0){
    G.deathReason='Killed in combat!';
    endCombat(false);
    showScreen('gameover');
    return;
  }
  
  cb.round++;
  updateTopBar();
  showScreen('combat');
}

function endCombat(won=true){
  const p=G.player;
  p.totalKills+=G.combat.enemies.filter(e=>e.dead).length;
  G.combat=null;
  if(won){
    addLog('Combat victory!','hit');
    showScreen('city');
  }else{
    showScreen('gameover');
  }
}

// ─── BANKING ──────────────────────────────────────────────────
function bankDeposit(){
  const p=G.player;
  const amt=prompt('Deposit amount:',Math.floor(p.cash/2));
  if(!amt)return;
  const amount=Math.max(0,Math.floor(Number(amt)));
  if(amount<=0||amount>p.cash){addLog('Invalid amount!','dmg');return}
  p.cash-=amount;
  p.bankBalance+=amount;
  addLog(`Deposited $${fmt(amount)}`,'hit');
  updateTopBar();showScreen('bank');
}

function bankWithdraw(){
  const p=G.player;
  const amt=prompt('Withdraw amount:',Math.floor(p.bankBalance/2));
  if(!amt)return;
  const amount=Math.max(0,Math.floor(Number(amt)));
  if(amount<=0||amount>p.bankBalance){addLog('Invalid amount!','dmg');return}
  p.bankBalance-=amount;
  p.cash+=amount;
  addLog(`Withdrew $${fmt(amount)}`,'hit');
  updateTopBar();showScreen('bank');
}

function bankLoan(){
  const p=G.player;
  const available=LOAN_MAX-p.bankDebt;
  const amt=prompt('Loan amount (max $'+fmt(available)+'):',Math.min(5000,available));
  if(!amt)return;
  const amount=Math.max(0,Math.floor(Number(amt)));
  if(amount<=0||amount>available){addLog('Invalid amount!','dmg');return}
  bankTakeLoan(amount);
  p.cash+=amount;
  addLog(`Took loan of $${fmt(amount)}`,'');
  updateTopBar();showScreen('bank');
}

function bankRepay(){
  const p=G.player;
  const amt=prompt('Repay amount (debt: $'+fmt(p.bankDebt)+'):',Math.min(p.cash,p.bankDebt));
  if(!amt)return;
  const amount=Math.max(0,Math.floor(Number(amt)));
  if(amount<=0||amount>p.cash||amount>p.bankDebt){addLog('Invalid amount!','dmg');return}
  const repaid=bankRepayLoan(amount);
  p.cash-=amount;
  addLog(`Repaid $${fmt(amount)} of loan`,'hit');
  updateTopBar();showScreen('bank');
}

function bankInvest(idx){
  const p=G.player;
  const inv=INVESTMENT_OPTIONS[idx];
  if(p.cash<inv.min){addLog('Not enough cash!','dmg');return}
  p.cash-=inv.min;
  p.investments[idx]={amount:inv.min,day:p.day,returns:0};
  addLog(`Invested $${fmt(inv.min)} in ${inv.n}`,'hit');
  updateTopBar();showScreen('bank');
}

// ─── CREW ─────────────────────────────────────────────────────
function hireCrew(){
  const p=G.player;
  const cost=200+R(0,200);
  if(p.cash<cost){addLog('Not enough cash!','dmg');return}
  p.cash-=cost;
  const newCrew={name:pick(CREW_FIRST)+' '+pick(CREW_LAST),role:pick(CREW_ROLES),
    skill:R(20,70),morale:R(40,80),salary:R(5,25),loyalty:R(30,70),
    exp:R(0,50),traits:[pick(CREW_TRAITS),pick(CREW_TRAITS)],hp:100,maxHp:100};
  p.crew.push(newCrew);
  addLog(`Hired ${newCrew.name} as ${newCrew.role}`,'hit');
  updateTopBar();showScreen('crew');
}

// ─── WAREHOUSE ────────────────────────────────────────────────
function buyWarehouse(){
  const p=G.player;
  const cost=3000+R(0,2000);
  if(p.cash<cost){addLog('Not enough cash!','dmg');return}
  p.cash-=cost;
  p.warehouses[p.currentCity]={capacity:50,goods:{},security:R(1,3)};
  addLog('Bought warehouse!','hit');
  updateTopBar();showScreen('warehouse');
}

function whStore(name){
  const p=G.player,wh=p.warehouses[p.currentCity];
  if(!wh||!p.cargo[name]){addLog('Nothing to store!','dmg');return}
  const total=Object.values(wh.goods).reduce((a,b)=>a+b,0);
  if(total>=wh.capacity){addLog('Warehouse full!','dmg');return}
  p.cargo[name]--;
  if(p.cargo[name]===0)delete p.cargo[name];
  wh.goods[name]=(wh.goods[name]||0)+1;
  addLog(`Stored ${name} in warehouse`,'');
  showScreen('warehouse');
}

function whRetrieve(name){
  const p=G.player,wh=p.warehouses[p.currentCity];
  if(!wh||!wh.goods[name]){addLog('None in warehouse!','dmg');return}
  const tc=Object.values(p.cargo).reduce((a,b)=>a+b,0);
  if(tc>=p.cargoMax){addLog('Cargo full!','dmg');return}
  wh.goods[name]--;
  if(wh.goods[name]===0)delete wh.goods[name];
  p.cargo[name]=(p.cargo[name]||0)+1;
  addLog(`Retrieved ${name} from warehouse`,'');
  showScreen('warehouse');
}

function dropCargo(name){
  const p=G.player;
  if(!p.cargo[name])return;
  delete p.cargo[name];
  addLog(`Dropped ${name}`,'miss');
  showScreen('inventory');
}

// ─── DAY ADVANCE ──────────────────────────────────────────────
function doAdvanceDay(){
  const p=G.player;
  p.day++;
  // Weekly reset
  if(p.day%7===0){
    p.week++;
    updatePrices(true);
    generateNews();
    addLog('Weekly market reset!','hit');
  }else{
    updatePrices(false);
  }
  // Monthly check
  if(p.day%30===0){
    p.month++;
    // Crew salary
    const totalSalary=p.crew.reduce((a,c)=>a+c.salary,0);
    if(p.cash>=totalSalary){
      p.cash-=totalSalary;
      addLog(`Paid crew salaries: -$${fmt(totalSalary)}`,'');
    }else{
      // Can't pay - morale drops
      p.crew.forEach(c=>c.morale=Math.max(0,c.morale-15));
      addLog('Crew morale dropping - can\'t pay salaries!','dmg');
    }
    // Auto-loan payment
    if(p.bankDebt>0){
      const payment=Math.min(p.cash,Math.round(p.bankDebt*0.1));
      if(payment>0){
        p.cash-=payment;
        bankRepayLoan(payment);
        addLog(`Auto-loan payment: -$${fmt(payment)}`,'');
      }
    }
  }
  // Interest every 3-4 days
  if(p.day%3===0&&p.bankDebt>0){
    const interest=applyPeriodicInterest();
    if(interest>0)addLog(`Interest charged: +$${fmt(interest)} debt`,'dmg');
  }
  // Heat decay
  if(p.heat>0)p.heat=Math.max(0,p.heat-1);
  // Auto-repair
  if(p.upgrades.autorepair&&p.hp<p.maxHp){
    p.hp=Math.min(p.maxHp,p.hp+p.upgrades.autorepair);
  }
  // Crew morale natural recovery
  p.crew.forEach(c=>{if(c.morale<80)c.morale=Math.min(100,c.morale+2)});
  // Random events
  if(R(1,5)===1){
    const event=pick(TRAVEL_EVENTS);
    startTravelEvent(event);
    return;
  }
  // Check bankruptcy
  if(p.bankDebt>=BANKRUPTCY_DEBT){
    G.deathReason='Bankrupt! Debt exceeded $'+fmt(BANKRUPTCY_DEBT);
    showScreen('gameover');
    return;
  }
  // Check death
  if(p.hp<=0){
    G.deathReason='Your ship was destroyed!';
    showScreen('gameover');
    return;
  }
  addLog(`Day ${p.day} — ${G.world[p.currentCity].name}`,'');
  updateTopBar();showScreen('city');
}

// ─── POLICE QTE ───────────────────────────────────────────────
function startPoliceQTE(){
  const p=G.player;
  const scenarios=[
    {title:'CODEBREAKER',desc:'Crack the checkpoint code to slip through!',type:'code'},
    {title:'QUICK MATCH',desc:'Match the pattern before they search you!',type:'pattern'},
    {title:'BLUFF CHECK',desc:'Convince them you\'re just a merchant!',type:'dialogue'},
    {title:'ROADBLOCK',desc:'Navigate around the police roadblock!',type:'reflex'},
    {title:'INSPECTION',desc:'Hide your contraband in time!',type:'timing'},
  ];
  const scenario=pick(scenarios);
  G.qteData={type:scenario.type,rounds:3,score:0,scenario};
  showScreen('qte');
  renderQTEContent();
}

function renderQTEContent(){
  const c=document.getElementById('qte-content');
  if(!c)return;
  const qte=G.qteData;
  const tmpl=qte.scenario;
  
  c.innerHTML=`<div style="text-align:center;padding:20px">
    <div style="font-size:16px;color:var(--cyan);margin-bottom:12px">${tmpl.title}</div>
    <div style="font-size:12px;color:var(--text2);margin-bottom:16px">${tmpl.desc}</div>
    <div style="font-size:11px;color:var(--yellow)">Round ${qte.rounds+1}/3 | Score: ${qte.score}</div>
    <div style="margin:20px 0">
      <button class="btn btn-green" onclick="qteAction('talk')">💬 Talk</button>
      <button class="btn btn-yellow" onclick="qteAction('bribe')">💰 Bribe ($200)</button>
      <button class="btn btn-red" onclick="qteAction('run')">🏃 Run</button>
    </div>
  </div>`;
}

function qteAction(action){
  const p=G.player;
  const qte=G.qteData;
  
  if(action==='talk'){
    const success=Math.random()<0.5+p.skills.neg*0.01;
    if(success){
      qte.score+=100;
      addLog('Convinced the officers!','hit');
    }else{
      addLog('They don\'t believe you!','dmg');
      p.heat=Math.min(100,p.heat+10);
    }
  }else if(action==='bribe'){
    if(p.cash<200){addLog('Not enough cash!','dmg');return}
    const response=getEnforcementResponse();
    const cost=Math.round(200*response.bribeMult);
    if(p.cash>=cost){
      p.cash-=cost;
      qte.score+=150;
      addLog(`Bribed cops: -$${fmt(cost)}`,'hit');
    }else{
      addLog('Offer rejected - too low!','dmg');
      p.heat=Math.min(100,p.heat+15);
    }
  }else if(action==='fight'){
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
  }else if(action==='run'){
    if(Math.random()<0.4+p.skills.nav*0.01){
      qte.score+=200;
      addLog('Escaped the cops!','hit');
    }else{
      const fine=R(100,500);
      p.cash=Math.max(0,p.cash-fine);
      p.heat=Math.min(100,p.heat+20);
      p.wanted=Math.min(5,p.wanted+1);
      addLog(`Caught! Fined $${fmt(fine)}`,'dmg');
    }
  }
  
  qte.rounds++;
  if(qte.rounds>=3||qte.score>=300){
    // QTE complete
    if(qte.score>=300){
      addLog('Cleared the checkpoint!','hit');
      showScreen('city');
    }else{
      addLog('Checkpoint cleared (barely)...','miss');
      showScreen('city');
    }
    G.qteData=null;
  }else{
    renderQTEContent();
  }
  updateTopBar();
}

// ─── SMUGGLER NPC ─────────────────────────────────────────────
function checkSmugglerEncounter(){
  const city=G.world[G.player.currentCity];
  if(city.economy==="Smuggler's Den"||city.crime>0.6||Math.random()<0.15){
    const names=['Shady Pete','The Ghost','Shadow Jack','Silk','Viper','Midnight','Razor'];
    const illegal=PRODUCTS.filter(p=>!p.leg);
    const offers=[];
    const numOffers=R(2,4);
    for(let i=0;i<numOffers;i++){
      const item=pick(illegal);
      const discount=Math.round(item.p*RF(0.4,0.7));
      offers.push({item,price:discount});
    }
    return{name:pick(names),offers,farewell:'Stay quiet out there.'};
  }
  return null;
}

function talkSmuggler(){
  const sm=G.smuggler;
  if(!sm)return;
  addHeat(R(3,8));
  
  G.openModal(`
    <div class="modal-title" style="color:var(--red)">🕵️ ${sm.name}</div>
    <div style="color:var(--text2);font-size:12px;margin:8px 0">"Psst... interested in some merchandise?"</div>
    <div style="margin:12px 0">
      ${sm.offers.map((o,i)=>`<div style="display:flex;justify-content:space-between;align-items:center;padding:8px;border-bottom:1px solid rgba(255,255,255,.05)">
        <div>
          <span style="color:var(--red)">${o.item.n}</span>
          <span style="color:var(--text2);font-size:11px;margin-left:8px">Market: ~$${fmt(o.item.p)}</span>
        </div>
        <div style="display:flex;gap:8px;align-items:center">
          <span style="color:var(--green)">$${fmt(o.price)}</span>
          <button class="btn btn-sm" onclick="buyFromSmuggler(${i})">Buy</button>
        </div>
      </div>`).join('')}
    </div>
    <div style="font-size:11px;color:var(--text3);margin-top:8px">Heat will increase with each purchase!</div>
    <button class="btn mt-2" onclick="G.closeModal();">Leave</button>
  `);
}

function buyFromSmuggler(idx){
  const sm=G.smuggler;
  if(!sm||!sm.offers[idx])return;
  const offer=sm.offers[idx];
  const p=G.player;
  
  // Ask for quantity
  const qtyStr=prompt(`How many ${offer.item.n}? (Price: $${fmt(offer.price)} each)`,1);
  if(!qtyStr)return;
  const qty=Math.max(1,Math.floor(Number(qtyStr)));
  if(qty<=0||isNaN(qty))return;
  
  const totalCost=offer.price*qty;
  if(p.cash<totalCost){
    addLog('Not enough cash!','dmg');
    return;
  }
  
  const tc=Object.values(p.cargo).reduce((a,b)=>a+b,0);
  if(tc+qty>p.cargoMax){
    addLog('Cargo hold full!','dmg');
    return;
  }
  
  p.cash-=totalCost;
  p.cargo[offer.item.n]=(p.cargo[offer.item.n]||0)+qty;
  addHeat(R(5,12));
  addLog(`Bought ${qty} ${offer.item.n} from smuggler`,'hit');
  
  // Remove the offer if fully bought or updatesm.offers.splice(idx,1);
    if(sm.offers.length===0){
      G.closeModal();
      G.smuggler=null;
  }else{
    talkSmuggler(); // Re-render modal with remaining offers
  }
  updateTopBar();
}

// ─── UTILITY ──────────────────────────────────────────────────
// Export functions to window (showScreen is defined in ui.js)
window.buyProduct=buyProduct;
window.sellProduct=sellProduct;
window.buyWeapon=buyWeapon;
window.buyAmmo=buyAmmo;
window.equipWeapon=equipWeapon;
window.reloadWeapon=reloadWeapon;
window.refuelShip=refuelShip;
window.buyUpgrade=buyUpgrade;
window.repairShip=repairShip;
window.doTravel=doTravel;
window.resolveEvent=resolveEvent;
window.combatAction=combatAction;
window.endCombat=endCombat;
window.bankDeposit=bankDeposit;
window.bankWithdraw=bankWithdraw;
window.bankLoan=bankLoan;
window.bankRepay=bankRepay;
window.bankInvest=bankInvest;
window.hireCrew=hireCrew;
window.buyWarehouse=buyWarehouse;
window.whStore=whStore;
window.whRetrieve=whRetrieve;
window.dropCargo=dropCargo;
window.doAdvanceDay=doAdvanceDay;
window.qteAction=qteAction;
window.talkSmuggler=talkSmuggler;
window.buyFromSmuggler=buyFromSmuggler;
window.commitCrimeDirect=commitCrimeDirect;
