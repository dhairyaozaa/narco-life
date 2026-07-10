// ═══════════════════════════════════════════════════════════════
// NARCO LIFE — Crime Mini-Games
// Interactive mini-games for each crime type
// ═══════════════════════════════════════════════════════════════

// ─── MINI-GAME STATE ─────────────────────────────────────────
let crimeMinigame={
  active:false,type:null,data:null,timer:null,score:0,
};

// ─── MINI-GAME TEMPLATES FOR EACH CRIME ──────────────────────
const CRIME_MINIGAMES={
  'Smuggling':{
    icon:'📦',title:'SMUGGLING RUN',
    desc:'Navigate your cargo past the checkpoint without being detected!',
    type:'memory',
    items:['📦','🛢️','⚱️','💎','💊','🔑','💰','📱'],
    rounds:5,
  },
  'Drug Trafficking':{
    icon:'💊',title:'DRUG TRAFFICKING',
    desc:'Mix the chemicals at the right time to create the product!',
    type:'timing',
    targetZone:30,
    rounds:4,
  },
  'Piracy':{
    icon:'🏴‍☠️',title:'PIRACY',
    desc:'Board the enemy vessel and take their cargo!',
    type:'combat',
    enemies:2,
  },
  'Weapons Trafficking':{
    icon:'🔫',title:'WEAPONS TRAFFICKING',
    desc:'Crack the safe to access the weapons cache!',
    type:'codebreak',
    codeLength:4,
    timeLimit:10,
  },
  'Counterfeiting':{
    icon:'💵',title:'COUNTERFEITING',
    desc:'Match the pattern to create perfect counterfeit bills!',
    type:'pattern',
    gridSize:4,
    rounds:3,
  },
  'Bribery':{
    icon:'🤝',title:'BRIBERY',
    desc:'Convince the official to look the other way!',
    type:'dialogue',
    options:['Offer $500','Mention connections','Make threat','Walk away'],
    correct:1,
  },
  'Extortion':{
    icon:'😈',title:'EXTORTION',
    desc:'Intimidate the merchant into paying protection money!',
    type:'meter',
    targetPos:75,
    tolerance:10,
  },
  'Armed Robbery':{
    icon:'🔫',title:'ARMED ROBBERY',
    desc:'Quick! Draw your weapon and control the situation!',
    type:'reflex',
    timeLimit:2000,
  },
  'Cargo Theft':{
    icon:'📦',title:'CARGO THEFT',
    desc:'Sneak past the guards and steal the cargo!',
    type:'stealth',
    guards:3,
  },
  'Identity Fraud':{
    icon:'🪪',title:'IDENTITY FRAUD',
    desc:'Forge the perfect identity documents!',
    type:'fillform',
    fields:['Name','DOB','ID Number','Address'],
  },
  'Money Laundering':{
    icon:'💰',title:'MONEY LAUNDERING',
    desc:'Route the money through shell companies to clean it!',
    type:'sorting',
    items:8,
    timeLimit:15,
  },
  'Black Market Dealing':{
    icon:'🏴',title:'BLACK MARKET DEALING',
    desc:'Haggle with the buyer to get the best price!',
    type:'haggle',
    startPrice:1000,
    targetPrice:1500,
    rounds:5,
  },
  'Murder':{
    icon:'💀',title:'MURDER',
    desc:'Take out the target. No witnesses.',
    type:'combat',
    enemies:1,
    difficulty:2,
  },
};

// ─── START MINI-GAME ─────────────────────────────────────────
function startCrimeMinigame(crimeType){
  const p=G.player;
  const template=CRIME_MINIGAMES[crimeType];
  if(!template)return commitCrimeDirect(crimeType);
  
  const crime=CRIME_TYPES.find(c=>c.n===crimeType);
  if(!crime)return;
  
  crimeMinigame={
    active:true,
    type:crimeType,
    template:template,
    data:{},
    score:0,
    startTime:Date.now(),
  };
  
  showScreen('crimeminigame');
  renderMinigameContent();
}

// ─── RENDER MINI-GAME CONTENT ────────────────────────────────
function renderMinigameContent(){
  const c=$('content');
  if(!c)return;
  
  const mg=crimeMinigame;
  const tmpl=mg.template;
  
  switch(tmpl.type){
    case 'memory': renderMemoryGame(c,tmpl); break;
    case 'timing': renderTimingGame(c,tmpl); break;
    case 'combat': renderCrimeCombat(c,tmpl); break;
    case 'codebreak': renderCodeBreak(c,tmpl); break;
    case 'pattern': renderPatternGame(c,tmpl); break;
    case 'dialogue': renderDialogueGame(c,tmpl); break;
    case 'meter': renderMeterGame(c,tmpl); break;
    case 'reflex': renderReflexGame(c,tmpl); break;
    case 'stealth': renderStealthGame(c,tmpl); break;
    case 'fillform': renderFormGame(c,tmpl); break;
    case 'sorting': renderSortingGame(c,tmpl); break;
    case 'haggle': renderHaggleGame(c,tmpl); break;
    default: finishMinigame(false);
  }
}

// ─── MEMORY GAME (Smuggling) ─────────────────────────────────
function renderMemoryGame(c,tmpl){
  const phase=crimeMinigame.data.phase||'show';
  const items=crimeMinigame.data.items||[];
  const userSequence=crimeMinigame.data.userSequence||[];
  const round=crimeMinigame.data.round||0;
  
  if(phase==='show'&&items.length===0){
    // Generate new sequence
    const seq=[];
    for(let i=0;i<tmpl.rounds;i++)seq.push(pick(tmpl.items));
    crimeMinigame.data.items=seq;
    crimeMinigame.data.showIndex=0;
    crimeMinigame.data.phase='show';
    // Show items one by one
    showMemorySequence(c,seq,0);
    return;
  }
  
  c.innerHTML=`<div class="animate-in">
    <div class="card" style="border-color:var(--red)">
      <div class="card-header neon-red" style="font-size:16px">${tmpl.icon} ${tmpl.title}</div>
      <div style="color:var(--text2);font-size:12px;margin:8px 0">${tmpl.desc}</div>
      <div style="font-size:11px;color:var(--cyan);margin-bottom:12px">Round ${round+1}/${tmpl.rounds} | Score: ${crimeMinigame.score}</div>
      <div class="divider"></div>
      <div style="font-size:13px;color:var(--text);margin:12px 0">Click the items in the order they appeared:</div>
      <div style="display:flex;gap:12px;flex-wrap:wrap;justify-content:center;margin:16px 0">
        ${tmpl.items.map((item,i)=>`<button class="btn" style="font-size:24px;padding:16px;min-width:60px" onclick="memoryPick('${item}')">${item}</button>`).join('')}
      </div>
      <div style="font-size:11px;color:var(--text2);margin-top:12px">Your sequence: ${userSequence.length?userSequence.join(' '):'(click items above)'}</div>
      <div id="minigame-result" class="mt-2"></div>
    </div>
  </div>`;
}

function showMemorySequence(c,seq,idx){
  if(!crimeMinigame.active)return;
  if(idx>=seq.length){
    crimeMinigame.data.phase="pick";
    crimeMinigame.data.userSequence=[];
    renderMinigameContent();
    return;
  }
  c.innerHTML=`<div class="animate-in">
    <div class="card" style="border-color:var(--red)">
      <div class="card-header neon-red" style="font-size:16px">📦 SMUGGLING RUN</div>
      <div style="font-size:13px;color:var(--text);margin:16px 0">Memorize this sequence:</div>
      <div style="display:flex;gap:8px;justify-content:center;margin:20px 0">
        ${seq.map((item,i)=>`<div style="font-size:32px;padding:12px;background:${i===idx?'var(--cyan)':'var(--bg3)'};border-radius:8px;border:2px solid ${i===idx?'var(--cyan)':'rgba(255,255,255,.1)'};transition:all .3s">${item}</div>`).join('')}
      </div>
      <div style="font-size:11px;color:var(--text2)">Item ${idx+1} of ${seq.length}</div>
    </div>
  </div>`;
  setTimeout(()=>showMemorySequence(c,seq,idx+1),800);
}

window.memoryPick=function(item){
  const mg=crimeMinigame;
  const seq=mg.data.items;
  const userSeq=mg.data.userSequence;
  userSeq.push(item);
  
  // Check if correct so far
  const idx=userSeq.length-1;
  if(userSeq[idx]!==seq[idx]){
    finishMinigame(false);
    return;
  }
  
  if(userSeq.length===seq.length){
    // Completed this round
    mg.score+=100;
    mg.data.round=(mg.data.round||0)+1;
    if(mg.data.round>=mg.template.rounds){
      finishMinigame(true);
    }else{
      mg.data.items=[];
      mg.data.phase='show';
      mg.data.userSequence=[];
      renderMinigameContent();
    }
  }else{
    renderMinigameContent();
  }
};

// ─── TIMING GAME (Drug Trafficking) ──────────────────────────
function renderTimingGame(c,tmpl){
  const phase=crimeMinigame.data.phase||'ready';
  const round=crimeMinigame.data.round||0;
  const barPos=crimeMinigame.data.barPos||0;
  const barDir=crimeMinigame.data.barDir||1;
  
  c.innerHTML=`<div class="animate-in">
    <div class="card" style="border-color:var(--red)">
      <div class="card-header neon-red" style="font-size:16px">${tmpl.icon} ${tmpl.title}</div>
      <div style="color:var(--text2);font-size:12px;margin:8px 0">${tmpl.desc}</div>
      <div style="font-size:11px;color:var(--cyan);margin-bottom:12px">Round ${round+1}/${tmpl.rounds} | Score: ${crimeMinigame.score}</div>
      <div class="divider"></div>
      <div style="font-size:13px;color:var(--text);margin:12px 0">Stop the mixer in the GREEN zone!</div>
      <div style="position:relative;height:60px;background:var(--bg);border-radius:8px;margin:20px 0;overflow:hidden">
        <div style="position:absolute;left:35%;width:30%;height:100%;background:rgba(0,255,136,.2);border:2px solid var(--green)"></div>
        <div id="timing-bar" style="position:absolute;left:${barPos}%;width:4px;height:100%;background:var(--red);transition:left .05s"></div>
      </div>
      <button class="btn btn-red" onclick="timingStop()" style="margin-top:12px">STOP!</button>
      <div id="minigame-result" class="mt-2"></div>
    </div>
  </div>`;
  
  if(phase==='ready'){
    crimeMinigame.data.barPos=0;
    crimeMinigame.data.barDir=1;
    crimeMinigame.data.phase='moving';
    animateTimingBar();
  }
}

function animateTimingBar(){
  if(!crimeMinigame.active||crimeMinigame.data.phase!=='moving')return;
  crimeMinigame.data.barPos+=crimeMinigame.data.barDir*2;
  if(crimeMinigame.data.barPos>=95)crimeMinigame.data.barDir=-1;
  if(crimeMinigame.data.barPos<=0)crimeMinigame.data.barDir=1;
  const bar=document.getElementById('timing-bar');
  if(bar)bar.style.left=crimeMinigame.data.barPos+'%';
  crimeMinigame.timer=requestAnimationFrame(animateTimingBar);
}

window.timingStop=function(){
  crimeMinigame.data.phase='stopped';
  if(crimeMinigame.timer)cancelAnimationFrame(crimeMinigame.timer);
  const pos=crimeMinigame.data.barPos;
  const success=pos>=35&&pos<=65;
  
  if(success){
    crimeMinigame.score+=100;
    crimeMinigame.data.round=(crimeMinigame.data.round||0)+1;
    if(crimeMinigame.data.round>=crimeMinigame.template.rounds){
      finishMinigame(true);
    }else{
      crimeMinigame.data.phase='ready';
      crimeMinigame.data.barPos=0;
      renderMinigameContent();
    }
  }else{
    finishMinigame(false);
  }
};

// ─── CODE BREAKER (Weapons Trafficking) ──────────────────────
function renderCodeBreak(c,tmpl){
  const phase=crimeMinigame.data.phase||'playing';
  const code=crimeMinigame.data.code||[];
  const guess=crimeMinigame.data.guess||[];
  const attempts=crimeMinigame.data.attempts||[];
  const timeLeft=crimeMinigame.data.timeLeft||tmpl.timeLimit;
  
  if(code.length===0){
    // Generate code
    const newCode=[];
    for(let i=0;i<tmpl.codeLength;i++)newCode.push(R(0,9));
    crimeMinigame.data.code=newCode;
    crimeMinigame.data.guess=[];
    crimeMinigame.data.attempts=[];
    crimeMinigame.data.timeLeft=tmpl.timeLimit;
    crimeMinigame.data.startTime=Date.now();
    startCodeTimer();
  }
  
  c.innerHTML=`<div class="animate-in">
    <div class="card" style="border-color:var(--red)">
      <div class="card-header neon-red" style="font-size:16px">${tmpl.icon} ${tmpl.title}</div>
      <div style="color:var(--text2);font-size:12px;margin:8px 0">${tmpl.desc}</div>
      <div style="font-size:11px;color:var(--cyan);margin-bottom:12px">Time: ${timeLeft}s | Score: ${crimeMinigame.score}</div>
      <div class="divider"></div>
      <div style="font-size:13px;color:var(--text);margin:12px 0">Crack the ${tmpl.codeLength}-digit code! (Red = wrong, Yellow = right digit wrong place, Green = correct)</div>
      <div style="display:flex;gap:8px;justify-content:center;margin:16px 0">
        ${[0,1,2,3,4,5,6,7,8,9].map(n=>`<button class="btn btn-sm" style="font-size:16px;padding:12px;min-width:40px" onclick="codeBreakInput(${n})">${n}</button>`).join('')}
      </div>
      <div style="font-size:12px;color:var(--text);margin:8px 0">Your guess: ${guess.length?guess.join(' '):'(click numbers)'}</div>
      <div style="margin:12px 0">
        ${attempts.map(a=>`<div style="font-size:11px;margin:4px 0;color:var(--text2)">${a.guess.join(' ')} → ${a.feedback.join(' ')}</div>`).join('')}
      </div>
      <div id="minigame-result" class="mt-2"></div>
    </div>
  </div>`;
}

function startCodeTimer(){
  if(!crimeMinigame.active)return;
  if(crimeMinigame.data.phase!=='playing'&&crimeMinigame.data.timeLeft){return;}

  crimeMinigame.data.timeLeft--;
  if(crimeMinigame.data.timeLeft<=0){
    finishMinigame(false);
    return;
  }
  crimeMinigame.timer=setTimeout(startCodeTimer,1000);
}

window.codeBreakInput=function(n){
  const mg=crimeMinigame;
  mg.data.guess.push(n);
  
  if(mg.data.guess.length===mg.template.codeLength){
    // Check guess
    const feedback=[];
    const code=mg.data.code;
    const guess=mg.data.guess;
    const codeUsed=new Array(code.length).fill(false);
    const guessUsed=new Array(guess.length).fill(false);
    
    // First pass: exact matches
    for(let i=0;i<code.length;i++){
      if(guess[i]===code[i]){
        feedback.push('🟢');
        codeUsed[i]=true;
        guessUsed[i]=true;
      }
    }
    // Second pass: wrong position
    for(let i=0;i<code.length;i++){
      if(guessUsed[i])continue;
      for(let j=0;j<code.length;j++){
        if(!codeUsed[j]&&guess[i]===code[j]){
          feedback.push('🟡');
          codeUsed[j]=true;
          break;
        }
      }
    }
    // Fill remaining as wrong
    while(feedback.length<code.length)feedback.push('🔴');
    
    mg.data.attempts.push({guess:mg.data.guess.slice(),feedback});
    
    if(guess.every((v,i)=>v===code[i])){
      mg.score+=200;
      finishMinigame(true);
    }else if(mg.data.attempts.length>=6){
      finishMinigame(false);
    }
    mg.data.guess=[];
    renderMinigameContent();
  }
};

// ─── PATTERN GAME (Counterfeiting) ───────────────────────────
function renderPatternGame(c,tmpl){
  const round=crimeMinigame.data.round||0;
  const phase=crimeMinigame.data.phase||'show';
  const pattern=crimeMinigame.data.pattern||[];
  const selected=crimeMinigame.data.selected||[];
  
  if(pattern.length===0){
    // Generate pattern
    const newPattern=[];
    for(let i=0;i<6;i++)newPattern.push(R(0,tmpl.gridSize*tmpl.gridSize-1));
    crimeMinigame.data.pattern=newPattern;
    crimeMinigame.data.selected=[];
    crimeMinigame.data.phase='show';
    showPattern(c,newPattern,0);
    return;
  }
  
  c.innerHTML=`<div class="animate-in">
    <div class="card" style="border-color:var(--red)">
      <div class="card-header neon-red" style="font-size:16px">${tmpl.icon} ${tmpl.title}</div>
      <div style="color:var(--text2);font-size:12px;margin:8px 0">${tmpl.desc}</div>
      <div style="font-size:11px;color:var(--cyan);margin-bottom:12px">Round ${round+1}/${tmpl.rounds} | Score: ${crimeMinigame.score}</div>
      <div class="divider"></div>
      <div style="font-size:13px;color:var(--text);margin:12px 0">Click the cells in the pattern order!</div>
      <div style="display:grid;grid-template-columns:repeat(${tmpl.gridSize},1fr);gap:4px;max-width:300px;margin:16px auto">
        ${Array(tmpl.gridSize*tmpl.gridSize).fill(0).map((_,i)=>`<button class="btn btn-sm" style="font-size:16px;padding:12px;${selected.includes(i)?'background:rgba(0,255,136,.2);border-color:var(--green)':''}" onclick="patternPick(${i})">${selected.indexOf(i)>=0?selected.indexOf(i)+1:''}</button>`).join('')}
      </div>
      <div style="font-size:11px;color:var(--text2)">Selected: ${selected.length}/6</div>
      <div id="minigame-result" class="mt-2"></div>
    </div>
  </div>`;
}

function showPattern(c,pattern,idx){
  if(!crimeMinigame.active)return;
  if(idx>=pattern.length){
    crimeMinigame.data.phase="pick";
    crimeMinigame.data.selected=[];
    renderMinigameContent();
    return;
  }
  const gridSize=crimeMinigame.template.gridSize;
  c.innerHTML=`<div class="animate-in">
    <div class="card" style="border-color:var(--red)">
      <div class="card-header neon-red" style="font-size:16px">💵 COUNTERFEITING</div>
      <div style="font-size:13px;color:var(--text);margin:16px 0">Memorize the pattern! (${idx+1}/${pattern.length})</div>
      <div style="display:grid;grid-template-columns:repeat(${gridSize},1fr);gap:4px;max-width:300px;margin:16px auto">
        ${Array(gridSize*gridSize).fill(0).map((_,i)=>`<div style="font-size:16px;padding:12px;background:${pattern.indexOf(i)>=0&&pattern.indexOf(i)<=idx?'var(--cyan)':'var(--bg3)'};border-radius:4px;text-align:center;border:2px solid ${pattern.indexOf(i)>=0&&pattern.indexOf(i)<=idx?'var(--cyan)':'rgba(255,255,255,.1)'};transition:all .3s">${pattern.indexOf(i)>=0&&pattern.indexOf(i)<=idx?'✓':''}</div>`).join('')}
      </div>
    </div>
  </div>`;
  setTimeout(()=>showPattern(c,pattern,idx+1),600);
}

window.patternPick=function(idx){
  const mg=crimeMinigame;
  if(mg.data.selected.includes(idx))return;
  mg.data.selected.push(idx);
  
  if(mg.data.selected.length===6){
    // Check pattern
    const correct=mg.data.pattern.every((v,i)=>mg.data.selected[i]===v);
    if(correct){
      mg.score+=150;
      mg.data.round=(mg.data.round||0)+1;
      if(mg.data.round>=mg.template.rounds){
        finishMinigame(true);
      }else{
        mg.data.pattern=[];
        mg.data.selected=[];
        mg.data.phase='show';
        renderMinigameContent();
      }
    }else{
      finishMinigame(false);
    }
  }else{
    renderMinigameContent();
  }
};

// ─── DIALOGUE GAME (Bribery) ─────────────────────────────────
function renderDialogueGame(c,tmpl){
  const round=crimeMinigame.data.round||0;
  const selected=crimeMinigame.data.selected||[];
  
  const dialogues=[
    {q:'The official eyes you suspiciously. What do you say?',opts:['I have $500 for you.','I know your boss personally.','Do what I say or else.','I\'ll be going now.'],correct:0},
    {q:'He scoffs. "That\'s not enough." You respond:',opts:['Double it to $1000.','I have dirt on you.','Fine, I\'ll leave.','I\'ll report you.'],correct:0},
    {q:'He hesitates. "I could get in trouble..." You say:',opts:['Nobody needs to know.','I\'ll make it worth your while.','You have no choice.','Forget it then.'],correct:1},
  ];
  
  const dialogue=dialogues[round%dialogues.length];
  
  c.innerHTML=`<div class="animate-in">
    <div class="card" style="border-color:var(--red)">
      <div class="card-header neon-red" style="font-size:16px">${tmpl.icon} ${tmpl.title}</div>
      <div style="color:var(--text2);font-size:12px;margin:8px 0">${tmpl.desc}</div>
      <div style="font-size:11px;color:var(--cyan);margin-bottom:12px">Round ${round+1}/3 | Score: ${crimeMinigame.score}</div>
      <div class="divider"></div>
      <div style="font-size:14px;color:var(--text);margin:16px 0;padding:12px;background:var(--bg);border-radius:8px;border-left:3px solid var(--yellow)">
        "${dialogue.q}"
      </div>
      <div style="margin:16px 0">
        ${dialogue.opts.map((opt,i)=>`<button class="btn" style="display:block;width:100%;text-align:left;margin:8px 0" onclick="dialoguePick(${i},${dialogue.correct})">${i+1}. ${opt}</button>`).join('')}
      </div>
      <div id="minigame-result" class="mt-2"></div>
    </div>
  </div>`;
}

window.dialoguePick=function(choice,correct){
  const mg=crimeMinigame;
  if(choice===correct){
    mg.score+=100;
    mg.data.round=(mg.data.round||0)+1;
    if(mg.data.round>=3){
      finishMinigame(true);
    }else{
      renderMinigameContent();
    }
  }else{
    finishMinigame(false);
  }
};

// ─── METER GAME (Extortion) ──────────────────────────────────
function renderMeterGame(c,tmpl){
  const phase=crimeMinigame.data.phase||'moving';
  const meterPos=crimeMinigame.data.meterPos||0;
  const meterDir=crimeMinigame.data.meterDir||1;
  
  c.innerHTML=`<div class="animate-in">
    <div class="card" style="border-color:var(--red)">
      <div class="card-header neon-red" style="font-size:16px">${tmpl.icon} ${tmpl.title}</div>
      <div style="color:var(--text2);font-size:12px;margin:8px 0">${tmpl.desc}</div>
      <div style="font-size:11px;color:var(--cyan);margin-bottom:12px">Score: ${crimeMinigame.score}</div>
      <div class="divider"></div>
      <div style="font-size:13px;color:var(--text);margin:12px 0">Stop the meter in the TARGET zone!</div>
      <div style="position:relative;height:60px;background:var(--bg);border-radius:8px;margin:20px 0;overflow:hidden">
        <div style="position:absolute;left:65%;width:20%;height:100%;background:rgba(255,214,0,.2);border:2px solid var(--yellow)"></div>
        <div id="meter-bar" style="position:absolute;left:${meterPos}%;width:4px;height:100%;background:var(--red);transition:left .03s"></div>
      </div>
      <button class="btn btn-yellow" onclick="meterStop()" style="margin-top:12px">STOP!</button>
      <div id="minigame-result" class="mt-2"></div>
    </div>
  </div>`;
  
  if(phase==='ready'||phase==='moving'){
    crimeMinigame.data.meterPos=0;
    crimeMinigame.data.meterDir=1;
    crimeMinigame.data.phase='moving';
    animateMeterBar();
  }
}

function animateMeterBar(){
  if(!crimeMinigame.active||crimeMinigame.data.phase!=='moving')return;
  crimeMinigame.data.meterPos+=crimeMinigame.data.meterDir*3;
  if(crimeMinigame.data.meterPos>=95)crimeMinigame.data.meterDir=-1;
  if(crimeMinigame.data.meterPos<=0)crimeMinigame.data.meterDir=1;
  const bar=document.getElementById('meter-bar');
  if(bar)bar.style.left=crimeMinigame.data.meterPos+'%';
  crimeMinigame.timer=requestAnimationFrame(animateMeterBar);
}

window.meterStop=function(){
  crimeMinigame.data.phase='stopped';
  if(crimeMinigame.timer)cancelAnimationFrame(crimeMinigame.timer);
  const pos=crimeMinigame.data.meterPos;
  const success=pos>=65&&pos<=85;
  
  if(success){
    crimeMinigame.score+=150;
    finishMinigame(true);
  }else{
    finishMinigame(false);
  }
};

// ─── REFLEX GAME (Armed Robbery) ─────────────────────────────
function renderReflexGame(c,tmpl){
  const phase=crimeMinigame.data.phase||'waiting';
  
  c.innerHTML=`<div class="animate-in">
    <div class="card" style="border-color:var(--red)">
      <div class="card-header neon-red" style="font-size:16px">${tmpl.icon} ${tmpl.title}</div>
      <div style="color:var(--text2);font-size:12px;margin:8px 0">${tmpl.desc}</div>
      <div class="divider"></div>
      ${phase==='waiting'?`<div style="font-size:16px;color:var(--yellow);margin:20px 0;text-align:center">Wait for the signal...</div>
        <div style="text-align:center"><button class="btn btn-sm" disabled>Don't click yet!</button></div>`:
        phase==='go'?`<div style="font-size:20px;color:var(--green);margin:20px 0;text-align:center">🔥 NOW! CLICK! 🔥</div>
        <div style="text-align:center"><button class="btn btn-green" onclick="reflexClick()">DRAW!</button></div>`:
        phase==='result'?`<div style="font-size:16px;color:${crimeMinigame.data.success?'var(--green)':'var(--red)'};margin:20px 0;text-align:center">${crimeMinigame.data.success?'✓ You drew in time!':'✗ Too slow!'}</div>
        <div style="text-align:center"><button class="btn btn-green" onclick="finishMinigame(${crimeMinigame.data.success})">Continue</button></div>`:''}
      <div id="minigame-result" class="mt-2"></div>
    </div>
  </div>`;
  
  if(phase==='waiting'){
    const delay=1000+Math.random()*2000;
    setTimeout(()=>{
      if(crimeMinigame.active&&crimeMinigame.data.phase==='waiting'){
        crimeMinigame.data.phase='go';
        crimeMinigame.data.goTime=Date.now();
        renderMinigameContent();
        // Auto-fail if not clicked in time
        setTimeout(()=>{
          if(crimeMinigame.active&&crimeMinigame.data.phase==='go'){
            crimeMinigame.data.success=false;
            crimeMinigame.data.phase='result';
            renderMinigameContent();
          }
        },tmpl.timeLimit);
      }
    },delay);
  }
}

window.reflexClick=function(){
  const mg=crimeMinigame;
  if(mg.data.phase!=='go')return;
  const reactionTime=Date.now()-mg.data.goTime;
  mg.data.success=reactionTime<mg.template.timeLimit;
  mg.data.reactionTime=reactionTime;
  if(mg.data.success)mg.score+=200;
  mg.data.phase='result';
  renderMinigameContent();
};

// ─── STEALTH GAME (Cargo Theft) ──────────────────────────────
function renderStealthGame(c,tmpl){
  const phase=crimeMinigame.data.phase||'playing';
  const playerPos=crimeMinigame.data.playerPos||0;
  const guards=crimeMinigame.data.guards||[];
  const detected=crimeMinigame.data.detected||false;
  
  if(guards.length===0){
    // Generate guards
    const newGuards=[];
    for(let i=0;i<tmpl.guards;i++){
      newGuards.push({pos:R(2,8),dir:Math.random()>0.5?1:-1,range:1});
    }
    crimeMinigame.data.guards=newGuards;
    crimeMinigame.data.playerPos=0;
    crimeMinigame.data.detected=false;
    animateGuards();
  }
  
  c.innerHTML=`<div class="animate-in">
    <div class="card" style="border-color:var(--red)">
      <div class="card-header neon-red" style="font-size:16px">${tmpl.icon} ${tmpl.title}</div>
      <div style="color:var(--text2);font-size:12px;margin:8px 0">${tmpl.desc}</div>
      <div class="divider"></div>
      <div style="font-size:13px;color:var(--text);margin:12px 0">Move right to reach the cargo! Avoid guard vision cones!</div>
      <div style="position:relative;height:100px;background:var(--bg);border-radius:8px;margin:20px 0;overflow:hidden">
        <div style="position:absolute;left:${playerPos*10}%;width:20px;height:20px;background:var(--cyan);border-radius:50%;transition:left .2s;top:40px"></div>
        ${guards.map((g,i)=>`<div style="position:absolute;left:${g.pos*10}%;width:30px;height:30px;background:rgba(255,45,85,.3);border:2px solid var(--red);border-radius:4px;transition:left .3s;top:${10+i*25}px">👁️</div>`).join('')}
        <div style="position:absolute;right:0;top:40px;width:30px;height:20px;background:rgba(0,255,136,.3);border:2px solid var(--green);border-radius:4px">📦</div>
      </div>
      <div style="display:flex;gap:8px;justify-content:center">
        <button class="btn btn-sm" onclick="stealthMove(-1)">← Move Left</button>
        <button class="btn btn-sm btn-green" onclick="stealthMove(1)">Move Right →</button>
      </div>
      <div id="minigame-result" class="mt-2"></div>
    </div>
  </div>`;
}

function animateGuards(){
  if(!crimeMinigame.active)return;
  if(crimeMinigame.data.detected)return;

  const guards=crimeMinigame.data.guards;
  guards.forEach(g=>{
    g.pos+=g.dir*0.5;
    if(g.pos>=9)g.dir=-1;
    if(g.pos<=1)g.dir=1;
  });
  // Check detection
  const pPos=crimeMinigame.data.playerPos;
  guards.forEach(g=>{
    if(Math.abs(g.pos-pPos)<g.range){
      crimeMinigame.data.detected=true;
    }
  });
  if(crimeMinigame.data.detected){
    finishMinigame(false);
    return;
  }
  renderMinigameContent();
  crimeMinigame.timer=setTimeout(animateGuards,500);
}

window.stealthMove=function(dir){
  const mg=crimeMinigame;
  mg.data.playerPos=clamp(mg.data.playerPos+dir,0,10);
  if(mg.data.playerPos>=10){
    // Reached the cargo!
    finishMinigame(true);
  }
};

// ─── FORM GAME (Identity Fraud) ──────────────────────────────
function renderFormGame(c,tmpl){
  const filled=crimeMinigame.data.filled||{};
  
  c.innerHTML=`<div class="animate-in">
    <div class="card" style="border-color:var(--red)">
      <div class="card-header neon-red" style="font-size:16px">${tmpl.icon} ${tmpl.title}</div>
      <div style="color:var(--text2);font-size:12px;margin:8px 0">${tmpl.desc}</div>
      <div class="divider"></div>
      <div style="font-size:13px;color:var(--text);margin:12px 0">Fill in the correct information!</div>
      <div style="max-width:400px;margin:16px auto">
        ${tmpl.fields.map(field=>`<div style="margin:12px 0">
          <label style="font-size:11px;color:var(--cyan);display:block;margin-bottom:4px">${field}:</label>
          <input class="input" placeholder="Enter ${field.toLowerCase()}..." value="${filled[field]||''}" onchange="formFill('${field}',this.value)">
        </div>`).join('')}
      </div>
      <button class="btn btn-green" onclick="formSubmit()">Submit Documents</button>
      <div id="minigame-result" class="mt-2"></div>
    </div>
  </div>`;
}

window.formFill=function(field,value){
  crimeMinigame.data.filled=crimeMinigame.data.filled||{};
  crimeMinigame.data.filled[field]=value;
};

window.formSubmit=function(){
  const mg=crimeMinigame;
  const filled=mg.data.filled||{};
  const fields=mg.template.fields;
  const filledCount=fields.filter(f=>filled[f]&&filled[f].length>3).length;
  const success=filledCount>=3;
  if(success)mg.score+=100;
  finishMinigame(success);
};

// ─── SORTING GAME (Money Laundering) ─────────────────────────
function renderSortingGame(c,tmpl){
  const phase=crimeMinigame.data.phase||'playing';
  const accounts=crimeMinigame.data.accounts||[];
  const timeLeft=crimeMinigame.data.timeLeft||tmpl.timeLimit;
  const sorted=crimeMinigame.data.sorted||false;
  
  if(accounts.length===0){
    const amounts=[];
    for(let i=0;i<tmpl.items;i++)amounts.push(R(100,999));
    crimeMinigame.data.accounts=amounts.map((a,i)=>({amount:a,sorted:false}));
    crimeMinigame.data.timeLeft=tmpl.timeLimit;
    crimeMinigame.data.startTime=Date.now();
    startSortingTimer();
  }
  
  c.innerHTML=`<div class="animate-in">
    <div class="card" style="border-color:var(--red)">
      <div class="card-header neon-red" style="font-size:16px">${tmpl.icon} ${tmpl.title}</div>
      <div style="color:var(--text2);font-size:12px;margin:8px 0">${tmpl.desc}</div>
      <div style="font-size:11px;color:var(--cyan);margin-bottom:12px">Time: ${timeLeft}s | Score: ${crimeMinigame.score}</div>
      <div class="divider"></div>
      <div style="font-size:13px;color:var(--text);margin:12px 0">Click amounts from smallest to largest!</div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:center;margin:16px 0">
        ${accounts.map((a,i)=>`<button class="btn btn-sm" style="font-size:14px;padding:12px;${a.sorted?'opacity:.3':''}" onclick="sortingPick(${i})" ${a.sorted?'disabled':''}>$${a.amount}</button>`).join('')}
      </div>
      <div style="font-size:11px;color:var(--text2)">Sorted: ${accounts.filter(a=>a.sorted).length}/${tmpl.items}</div>
      <div id="minigame-result" class="mt-2"></div>
    </div>
  </div>`;
}

function startSortingTimer(){
  if(!crimeMinigame.active)return;
  crimeMinigame.data.timeLeft--;
  if(crimeMinigame.data.timeLeft<=0){
    finishMinigame(false);
    return;
  }
  crimeMinigame.timer=setTimeout(startSortingTimer,1000);
}

window.sortingPick=function(idx){
  const mg=crimeMinigame;
  const accounts=mg.data.accounts;
  // Find the smallest unsorted amount (value-based, not index-based)
  const unsorted=accounts.filter(a=>!a.sorted);
  if(unsorted.length===0)return;
  const smallestAmt=Math.min(...unsorted.map(a=>a.amount));
  const smallestIdx=accounts.findIndex(a=>a.amount===smallestAmt&&!a.sorted);
  
  if(idx===smallestIdx){
    accounts[idx].sorted=true;
    if(accounts.every(a=>a.sorted)){
      mg.score+=150;
      finishMinigame(true);
    }else{
      renderMinigameContent();
    }
  }else{
    finishMinigame(false);
  }
};

// ─── HAGGLE GAME (Black Market Dealing) ──────────────────────
function renderHaggleGame(c,tmpl){
  const round=crimeMinigame.data.round||0;
  const currentPrice=crimeMinigame.data.currentPrice||tmpl.startPrice;
  const offerCount=crimeMinigame.data.offerCount||0;
  
  c.innerHTML=`<div class="animate-in">
    <div class="card" style="border-color:var(--red)">
      <div class="card-header neon-red" style="font-size:16px">${tmpl.icon} ${tmpl.title}</div>
      <div style="color:var(--text2);font-size:12px;margin:8px 0">${tmpl.desc}</div>
      <div style="font-size:11px;color:var(--cyan);margin-bottom:12px">Round ${round+1}/5 | Current Price: $${fmt(currentPrice)} | Target: $${fmt(tmpl.targetPrice)}</div>
      <div class="divider"></div>
      <div style="font-size:13px;color:var(--text);margin:12px 0">Negotiate the price up! Choose your approach:</div>
      <div style="margin:16px 0">
        <button class="btn" style="display:block;width:100%;margin:8px 0" onclick="haggleChoice(0)">💬 "I can offer bulk discounts"</button>
        <button class="btn" style="display:block;width:100%;margin:8px 0" onclick="haggleChoice(1)">🗣️ "I have competitors interested"</button>
        <button class="btn" style="display:block;width:100%;margin:8px 0" onclick="haggleChoice(2)">🤝 "Let\'s make a fair deal"</button>
        <button class="btn btn-red" style="display:block;width:100%;margin:8px 0" onclick="haggleChoice(3)">🚶 "I\'ll walk away"</button>
      </div>
      <div id="minigame-result" class="mt-2"></div>
    </div>
  </div>`;
}

window.haggleChoice=function(choice){
  const mg=crimeMinigame;
  const tmpl=mg.template;
  const price=mg.data.currentPrice;
  
  const modifiers=[0.9,1.05,0.95,1.15];
  const newPrice=Math.round(price*modifiers[choice]);
  mg.data.currentPrice=newPrice;
  mg.data.offerCount=(mg.data.offerCount||0)+1;
  
  if(newPrice>=tmpl.targetPrice){
    mg.score+=200;
    finishMinigame(true);
  }else if(mg.data.offerCount>=5){
    finishMinigame(newPrice>=tmpl.targetPrice*0.8);
  }else{
    mg.data.round=(mg.data.round||0)+1;
    renderMinigameContent();
  }
};

// ─── CRIME COMBAT (Piracy, Murder) ───────────────────────────
function renderCrimeCombat(c,tmpl){
  const phase=crimeMinigame.data.phase||'fighting';
  const enemies=crimeMinigame.data.enemies||[];
  const playerHp=crimeMinigame.data.playerHp||100;
  const log=crimeMinigame.data.log||[];
  
  if(enemies.length===0){
    // Generate enemies
    const numEnemies=tmpl.enemies||1;
    const diff=tmpl.difficulty||1;
    const newEnemies=[];
    for(let i=0;i<numEnemies;i++){
      const template=pick(ENEMIES.filter(e=>!e.boss));
      newEnemies.push({...template,hp:Math.round(template.hp*diff),maxHp:Math.round(template.hp*diff),dead:false});
    }
    crimeMinigame.data.enemies=newEnemies;
    crimeMinigame.data.playerHp=100;
    crimeMinigame.data.log=[];
  }
  
  const p=G.player;
  const w=p.weapons[p.equipped]||null;
  
  c.innerHTML=`<div class="animate-in">
    <div class="card" style="border-color:var(--red)">
      <div class="card-header neon-red" style="font-size:16px">${tmpl.icon} ${tmpl.title}</div>
      <div style="color:var(--text2);font-size:12px;margin:8px 0">${tmpl.desc}</div>
      <div class="divider"></div>
      <div style="margin:12px 0">
        <span class="stat-label">YOUR HP</span>
        <div class="bar bar-green" style="width:200px"><div class="bar-fill" style="width:${playerHp}%"></div></div>
        <span style="font-size:11px;margin-left:8px">${playerHp}/100</span>
      </div>
      <div style="font-size:11px;color:var(--text2)">Weapon: ${w?w.n:'Fists'} | Ammo: ${w?w.currentAmmo:0}</div>
      <div class="divider"></div>
      <div style="font-size:13px;color:var(--cyan);margin:8px 0">ENEMIES</div>
      ${enemies.map((e,i)=>`<div style="padding:6px;border-left:3px solid var(--red);margin:6px 0;background:rgba(255,45,85,.03)">
        <div style="display:flex;justify-content:space-between">
          <span>${e.dead?'💀 ':''} ${e.n}</span>
          <span>${e.dead?'DEAD':e.hp+'/'+e.maxHp+' HP'}</span>
        </div>
        <div class="bar bar-red" style="width:100%;margin-top:4px"><div class="bar-fill" style="width:${(e.hp/e.maxHp)*100}%"></div></div>
      </div>`).join('')}
      <div class="divider"></div>
      <div style="font-size:11px;max-height:80px;overflow-y:auto;background:var(--bg);padding:8px;border-radius:4px">
        ${log.slice(-5).map(l=>`<div style="color:${l.type==='hit'?'var(--green)':l.type==='dmg'?'var(--red)':'var(--text2)'}">${l.msg}</div>`).join('')}
      </div>
      <div style="display:flex;gap:8px;margin-top:12px">
        <button class="btn" onclick="crimeCombatAction('attack')">⚔️ Attack</button>
        <button class="btn btn-yellow" onclick="crimeCombatAction('defend')">🛡️ Defend</button>
        <button class="btn btn-red" onclick="crimeCombatAction('flee')">🏃 Flee</button>
      </div>
      <div id="minigame-result" class="mt-2"></div>
    </div>
  </div>`;
}

window.crimeCombatAction=function(action){
  const mg=crimeMinigame;
  const p=G.player;
  const w=p.weapons[p.equipped]||null;
  const enemies=mg.data.enemies;
  const log=mg.data.log;
  
  if(action==='attack'){
    const target=enemies.find(e=>!e.dead);
    if(target){
      if(w&&w.currentAmmo>0){
        const dmg=Math.round(w.dmg*RF(0.8,1.2));
        const isCrit=Math.random()<w.crit;
        const finalDmg=isCrit?Math.round(dmg*1.8):dmg;
        target.hp-=finalDmg;
        w.currentAmmo--;
        log.push({msg:`You ${isCrit?'crit':'hit'} ${target.n} for ${finalDmg}!`,type:isCrit?'crit':'hit'});
        if(target.hp<=0){target.dead=true;log.push({msg:`${target.n} defeated!`,type:'crit'});}
      }else{
        const dmg=R(2,5);
        target.hp-=dmg;
        log.push({msg:`You punch ${target.n} for ${dmg}!`,type:'hit'});
        if(target.hp<=0){target.dead=true;log.push({msg:`${target.n} defeated!`,type:'crit'});}
      }
    }
  }else if(action==='defend'){
    log.push({msg:'You take a defensive stance (-50% damage)',type:'miss'});
    mg.data.defending=true;
  }else if(action==='flee'){
    if(Math.random()<0.5+p.skills.nav*0.01){
      finishMinigame(false);
      return;
    }
    log.push({msg:'Failed to flee!',type:'miss'});
  }
  
  // Check if all enemies dead
  if(enemies.every(e=>e.dead)){
    const loot=enemies.reduce((a,e)=>a+R(e.loot[0],e.loot[1]),0);
    mg.score+=loot;
    finishMinigame(true);
    return;
  }
  
  // Enemy turn
  enemies.filter(e=>!e.dead).forEach(e=>{
    if(Math.random()*100<e.acc){
      let dmg=Math.max(1,e.dmg-R(0,p.armor*0.3));
      if(mg.data.defending){dmg=Math.round(dmg*0.5);mg.data.defending=false;}
      mg.data.playerHp-=dmg;
      log.push({msg:`${e.n} hits you for ${dmg}!`,type:'dmg'});
    }else{
      log.push({msg:`${e.n} misses!`,type:'miss'});
    }
  });
  
  mg.data.defending=false;
  
  // Check player death
  if(mg.data.playerHp<=0){
    finishMinigame(false);
    return;
  }
  
  renderMinigameContent();
};

// ─── FINISH MINI-GAME ────────────────────────────────────────
function finishMinigame(success){
  const mg=crimeMinigame;
  const crime=CRIME_TYPES.find(c=>c.n===mg.type);
  const p=G.player;
  
  // Clean up timers
  if(mg.timer){
    clearTimeout(mg.timer);
    cancelAnimationFrame(mg.timer);
    mg.timer=null;
  }
  
  // Calculate rewards
  let money=0;
  let heat=crime?crime.heat:5;
  let wantedIncrease=0;
  
  if(success){
    money=R(crime?crime.bounty/2:100,crime?crime.bounty:500);
    money=Math.round(money*(1+mg.score/500));
    p.cash+=money;
    p.crimes++;
  }else{
    wantedIncrease=1;
    p.wanted=Math.min(5,p.wanted+wantedIncrease);
  }
  
  addHeat(success?heat:heat*1.5);
  
  // Show result
  const c=$('content');
  if(c){
    c.innerHTML=`<div class="animate-in">
      <div class="card" style="border-color:${success?'var(--green)':'var(--red)'}">
        <div class="card-header" style="color:${success?'var(--green)':'var(--red)'};font-size:18px">
          ${success?'✓ CRIME SUCCESSFUL!':'✗ CRIME FAILED!'}
        </div>
        <div style="margin:16px 0;font-size:14px;color:var(--text)">
          ${success?`You completed the ${mg.type} job!`:`The ${mg.type} went wrong!`}
        </div>
        ${success?`<div style="font-size:13px;color:var(--green);margin:8px 0">+$${fmt(money)}</div>`:''}
        <div style="font-size:11px;color:var(--yellow)">Heat: +${success?heat:Math.round(heat*1.5)}</div>
        ${!success?`<div style="font-size:11px;color:var(--red)">Wanted Level: +1</div>`:''}
        <div style="font-size:11px;color:var(--text2);margin-top:8px">Mini-game Score: ${mg.score}</div>
        <button class="btn btn-green mt-2" onclick="exitMinigame()">Continue</button>
      </div>
    </div>`;
  }
  
  mg.active=false;
  updateTopBar();
}

window.exitMinigame=function(){
  showScreen('crimes');
};

// ─── REGISTER MINI-GAME SCREEN ───────────────────────────────
// Add to renderContent router in ui.js
