// ═══════════════════════════════════════════════════════════════
// NARCO LIFE — Game Data
// All products, categories, cities, factions, events, crew
// ═══════════════════════════════════════════════════════════════

const CAT=['Food','Agriculture','Construction','Industrial','Technology','Luxury','Medical','Military','Black Market','Narcotics','Wildlife','Energy'];
const ILLEGAL_CATS=new Set(['Black Market','Narcotics']);

const PRODUCTS=[
  // Food
  {n:'Rice',c:'Food',p:12,leg:true},{n:'Wheat',c:'Food',p:10,leg:true},{n:'Corn',c:'Food',p:11,leg:true},
  {n:'Grain',c:'Food',p:8,leg:true},{n:'Coffee',c:'Food',p:45,leg:true},{n:'Tea',c:'Food',p:30,leg:true},
  {n:'Chocolate',c:'Food',p:55,leg:true},{n:'Sugar',c:'Food',p:18,leg:true},{n:'Salt',c:'Food',p:8,leg:true},
  {n:'Wine',c:'Food',p:65,leg:true},{n:'Whiskey',c:'Food',p:90,leg:true},{n:'Beer',c:'Food',p:20,leg:true},
  {n:'Fish',c:'Food',p:22,leg:true},{n:'Beef',c:'Food',p:38,leg:true},{n:'Vodka',c:'Food',p:50,leg:true},
  // Agriculture
  {n:'Cotton',c:'Agriculture',p:15,leg:true},{n:'Tobacco',c:'Agriculture',p:35,leg:true},{n:'Rubber',c:'Agriculture',p:28,leg:true},
  {n:'Wood',c:'Agriculture',p:20,leg:true},{n:'Leather',c:'Agriculture',p:45,leg:true},{n:'Wool',c:'Agriculture',p:22,leg:true},
  {n:'Fertilizer',c:'Agriculture',p:18,leg:true},
  // Construction
  {n:'Steel',c:'Construction',p:42,leg:true},{n:'Iron Ore',c:'Construction',p:25,leg:true},{n:'Copper',c:'Construction',p:55,leg:true},
  {n:'Cement',c:'Construction',p:15,leg:true},{n:'Glass',c:'Construction',p:30,leg:true},{n:'Marble',c:'Construction',p:85,leg:true},
  // Industrial
  {n:'Plastic',c:'Industrial',p:20,leg:true},{n:'Microchips',c:'Industrial',p:120,leg:true},{n:'Circuit Boards',c:'Industrial',p:180,leg:true},
  {n:'Engines',c:'Industrial',p:450,leg:true},{n:'Solar Panels',c:'Industrial',p:280,leg:true},{n:'Machinery',c:'Industrial',p:320,leg:true},
  {n:'Industrial Chemicals',c:'Industrial',p:65,leg:true},
  // Technology
  {n:'Phones',c:'Technology',p:350,leg:true},{n:'Laptops',c:'Technology',p:650,leg:true},{n:'GPUs',c:'Technology',p:500,leg:true},
  {n:'Servers',c:'Technology',p:1200,leg:true},{n:'Drones',c:'Technology',p:450,leg:true},{n:'RAM',c:'Technology',p:85,leg:true},
  // Luxury
  {n:'Diamonds',c:'Luxury',p:4500,leg:true},{n:'Gold',c:'Luxury',p:2200,leg:true},{n:'Silver',c:'Luxury',p:350,leg:true},
  {n:'Luxury Watches',c:'Luxury',p:1500,leg:true},{n:'Paintings',c:'Luxury',p:2800,leg:true},{n:'Rare Books',c:'Luxury',p:650,leg:true},
  {n:'Perfume',c:'Luxury',p:180,leg:true},
  // Medical
  {n:'Painkillers',c:'Medical',p:25,leg:true},{n:'Antibiotics',c:'Medical',p:45,leg:true},{n:'Vaccines',c:'Medical',p:120,leg:true},
  {n:'Surgical Equipment',c:'Medical',p:450,leg:true},{n:'Blood Bags',c:'Medical',p:85,leg:true},
  // Energy
  {n:'Oil',c:'Energy',p:65,leg:true},{n:'Diesel',c:'Energy',p:45,leg:true},{n:'Natural Gas',c:'Energy',p:30,leg:true},
  {n:'Coal',c:'Energy',p:22,leg:true},{n:'Biofuel',c:'Energy',p:35,leg:true},
  // Military (some illegal)
  {n:'Ammunition',c:'Military',p:35,leg:false},{n:'Body Armor',c:'Military',p:280,leg:true},{n:'Night Vision',c:'Military',p:650,leg:true},
  {n:'Explosives',c:'Military',p:380,leg:false},{n:'Weapon Parts',c:'Military',p:180,leg:false},
  {n:'Unregistered Firearms',c:'Military',p:1200,leg:false},
  // Black Market (all illegal)
  {n:'Counterfeit Cash',c:'Black Market',p:150,leg:false},{n:'Fake Passports',c:'Black Market',p:450,leg:false},
  {n:'Stolen Jewelry',c:'Black Market',p:650,leg:false},{n:'Smuggled Weapons',c:'Black Market',p:550,leg:false},
  {n:'Military Secrets',c:'Black Market',p:3500,leg:false},{n:'Hacked Data',c:'Black Market',p:1800,leg:false},
  {n:'Contraband Tobacco',c:'Black Market',p:180,leg:false},
  // Narcotics (all illegal)
  {n:'Cannabis',c:'Narcotics',p:45,leg:false},{n:'Cocaine',c:'Narcotics',p:850,leg:false},
  {n:'Heroin',c:'Narcotics',p:950,leg:false},{n:'Methamphetamine',c:'Narcotics',p:510,leg:false},
  {n:'MDMA',c:'Narcotics',p:380,leg:false},{n:'LSD',c:'Narcotics',p:250,leg:false},
  {n:'Fentanyl',c:'Narcotics',p:1200,leg:false},{n:'Opium',c:'Narcotics',p:450,leg:false},
  // Wildlife
  {n:'Ivory',c:'Wildlife',p:1800,leg:false},{n:'Rhino Horn',c:'Wildlife',p:5500,leg:false},
  {n:'Exotic Fish',c:'Wildlife',p:350,leg:true},{n:'Medicinal Herbs',c:'Wildlife',p:95,leg:true},
];

const WEAPONS=[
  {n:'Cheap 9mm',dmg:10,acc:65,ammo:'9mm',mag:8,cost:300,crit:.08,desc:'A worn-down 9mm'},
  {n:'9mm Pistol',dmg:15,acc:75,ammo:'9mm',mag:12,cost:600,crit:.1,desc:'Standard service pistol'},
  {n:'Desert Eagle',dmg:25,acc:70,ammo:'.45 ACP',mag:7,cost:1500,crit:.15,desc:'Chrome hand cannon'},
];
const AMMO_TYPES=['9mm','.45 ACP','.44 Magnum'];
const AMMO_PRICES={'9mm':450,'.45 ACP':580,'.44 Magnum':720};
const AMMO_QTY={'9mm':8,'.45 ACP':6,'.44 Magnum':5};

const ENEMIES=[
  {n:'Drunk Sailor',hp:30,dmg:8,acc:45,arm:0,loot:[10,50],desc:'Belligerent with a bottle'},
  {n:'Petty Thief',hp:25,dmg:10,acc:55,arm:0,loot:[15,60],desc:'Fast but fragile'},
  {n:'Smuggler Guard',hp:45,dmg:15,acc:60,arm:5,loot:[30,100],desc:'Armed and dangerous'},
  {n:'Pirate Grunt',hp:40,dmg:14,acc:55,arm:3,loot:[25,80],desc:'Standard pirate fodder'},
  {n:'Bounty Hunter',hp:55,dmg:18,acc:65,arm:10,loot:[50,150],desc:'Professional killer'},
  {n:'Police Officer',hp:50,dmg:12,acc:60,arm:15,loot:[10,40],desc:'Well-armored, calls backup',elite:true},
  {n:'Coast Guard Agent',hp:60,dmg:14,acc:65,arm:20,loot:[5,30],desc:'Tough government agent',elite:true},
  {n:'Gang Enforcer',hp:65,dmg:20,acc:60,arm:8,loot:[40,120],desc:'Muscular and relentless'},
  {n:'Elite Pirate',hp:70,dmg:22,acc:68,arm:12,loot:[80,200],desc:'Seasoned sea dog'},
  {n:'Military Patrol',hp:80,dmg:18,acc:70,arm:25,loot:[20,60],desc:'Heavily armored, disciplined',elite:true},
  {n:'Assassin',hp:45,dmg:30,acc:80,arm:5,loot:[100,300],desc:'Glass cannon, deadly accurate'},
  {n:'Mutineer',hp:50,dmg:16,acc:58,arm:5,loot:[30,90],desc:'Your own crew gone rogue'},
  {n:'Sea Monster',hp:120,dmg:25,acc:50,arm:15,loot:[200,500],boss:true,desc:'Massive creature of the deep'},
  {n:'Pirate Captain',hp:100,dmg:28,acc:72,arm:18,loot:[300,800],boss:true,desc:'Commands a crew of cutthroats'},
  {n:'Corrupt Admiral',hp:110,dmg:22,acc:75,arm:30,loot:[500,1000],boss:true,desc:'The law itself turned criminal'},
  {n:'Ghost Pirate',hp:90,dmg:35,acc:85,arm:10,loot:[150,400],boss:true,desc:'Supernatural terror of the seas'},
];

const ECONOMY_TYPES=['Port City','Industrial Hub','Agrarian Town','Mining Town','Tech Center','Luxury Resort',"Smuggler's Den",'Military Outpost','Financial Center','Frontier Town'];
const REGIONS=['Northern Waters','Southern Isles','Eastern Shores','Western Frontier','The Abyss','Coral Archipelago','Frozen Straits','Emerald Coast','Iron Gulf','Sapphire Basin'];
const CITY_PRE=['Black','Iron','Crimson','Shadow','Dark','Ghost','Silver','Gold','Red','Blue','Deep','Cold','Wild','Lost','Storm','Ash','Raven','Viper','Wolf','Scarlet'];
const CITY_SUF=['water','port','haven','ford','reach','gate','harbor','shore','bay','cove','island','point','dock','hollow','crest','vale','peak','ridge','falls','rock'];
const CITY_BACK=['A den of smugglers','Built on greed','Where law is for sale','The crossroads of trade','A city of masks','Fog and criminals','The last safe port','Powered by gunpowder','Old money whispers','Everyone hides something'];

const FACTIONS=[
  {n:'Merchant Guild',t:'trade',c:'#ffd600'},
  {n:'Buccaneers',t:'pirate',c:'#ff2d55'},
  {n:'Black Serpents',t:'crime',c:'#b71c1c'},
  {n:'Iron Brotherhood',t:'military',c:'#78909c'},
  {n:'Crimson Tide',t:'crime',c:'#d32f2f'},
  {n:'Night Owls',t:'thief',c:'#455a64'},
  {n:'Dock Rats',t:'smuggler',c:'#795548'},
  {n:'Enforcers',t:'law',c:'#2196f3'},
  {n:'Coast Guard',t:'law',c:'#42a5f5'},
  {n:'Government',t:'gov',c:'#eceff1'},
];

const BACKGROUNDS=[
  {n:'Street Urchin',desc:'Survived the slums by any means',stats:{trade:-5,travel:5,attack:10,defense:5},money:0.7},
  {n:'Merchant Child',desc:'Born into a trading family',stats:{trade:15,travel:5,attack:-5,defense:0},money:1.3},
  {n:'Ex-Soldier',desc:'Discharged under mysterious circumstances',stats:{trade:0,travel:5,attack:15,defense:10},money:0.9},
  {n:"Smuggler's Apprentice",desc:'Learned routes from a master',stats:{trade:5,travel:15,attack:0,defense:5},money:1.1},
  {n:'Fence',desc:'Specialized in moving stolen goods',stats:{trade:10,travel:0,attack:5,defense:10},money:1.2},
  {n:'Bounty Hunter',desc:'Hunted down wanted men',stats:{trade:-5,travel:10,attack:10,defense:5},money:1.0},
  {n:'Disgraced Noble',desc:'Stripped of everything, driven by ambition',stats:{trade:10,travel:0,attack:0,defense:10},money:1.5},
  {n:'Former Pirate',desc:'Retired from piracy, looking quieter',stats:{trade:0,travel:15,attack:10,defense:0},money:1.1},
  {n:'Forger',desc:'Master of documents and identities',stats:{trade:10,travel:5,attack:-5,defense:10},money:1.0},
  {n:'Chemist',desc:'Expert in chemistry... useful for certain products',stats:{trade:10,travel:0,attack:0,defense:5},money:1.2},
];

const PERKS=[
  {n:'Silver Tongue',desc:'+15% better buy/sell prices',cost:2,req:null,effect:'trade'},
  {n:'Road Warrior',desc:'-20% fuel consumption when traveling',cost:2,req:'travel',effect:'travel'},
  {n:'Quick Draw',desc:'+10% critical hit chance in combat',cost:2,req:'attack',effect:'attack'},
  {n:'Teflon',desc:'-20% heat gain from all sources',cost:3,req:null,effect:'heat'},
  {n:'Pack Mule',desc:'+30% cargo capacity',cost:3,req:null,effect:'cargo'},
  {n:'Street Smarts',desc:'+25% success on navigation skill checks',cost:3,req:null,effect:'nav'},
  {n:'Loaded Pockets',desc:'Start with +50% starting money',cost:3,req:null,effect:'money'},
  {n:'Combat Training',desc:'+15% accuracy in combat',cost:2,req:'attack',effect:'accuracy'},
  {n:'Iron Will',desc:'-30% damage taken in combat',cost:3,req:'defense',effect:'defense'},
  {n:'Smuggler Instinct',desc:'Half heat gain when carrying illegal goods',cost:3,req:null,effect:'smuggle'},
];

const SHIP_UPGRADES=[
  {n:'Cargo Hold',desc:'+20 cargo capacity',cost:5000,stat:'cargo',val:20},
  {n:'Hidden Compartments',desc:'Hide 15 units from inspections',cost:8000,stat:'hidden',val:15},
  {n:'Engine Upgrade',desc:'+2 speed, -10% fuel cost',cost:12000,stat:'speed',val:2},
  {n:'Armor Plating',desc:'+25 hull armor',cost:15000,stat:'armor',val:25},
  {n:'Fuel Tank Extension',desc:'+30 fuel capacity',cost:6000,stat:'fuel',val:30},
  {n:'Radar System',desc:'Avoid 40% random encounters',cost:10000,stat:'radar',val:40},
  {n:'Medical Bay',desc:'Heal crew 2x faster between trips',cost:7000,stat:'medbay',val:1},
  {n:'Auto Repair',desc:'Self-repair 5 hull HP per day',cost:11000,stat:'autorepair',val:5},
  {n:'Weapon Mounts',desc:'+30 combat damage bonus',cost:18000,stat:'weapons',val:30},
];

const DIFFICULTY={
  easy:{money:5000,cargo:60,fuel:100,enc:.15,label:'Easy',desc:'Forgiving markets'},
  normal:{money:2000,cargo:40,fuel:75,enc:.3,label:'Normal',desc:'Fair challenge'},
  hard:{money:800,cargo:30,fuel:50,enc:.45,label:'Hard',desc:'Ruthless world'},
  ironman:{money:500,cargo:25,fuel:40,enc:.5,label:'Ironman',desc:'Permadeath'},
};

const LOAN_MAX=10000;
const BANKRUPTCY_DEBT=8000;

const NEWS_TEMPLATES=[
  '{p} shortage in {c} — prices surge',
  '{c} celebrates harvest — {p} surplus',
  '{f} raids shipping lane near {c}',
  'Coast Guard crackdown in {c}',
  '{p} warehouse fire in {c}',
  '{c} governor declares emergency',
  'New trade route to {c2} opens',
  '{p} ban proposed in {c}',
  'Storm destroys {c} harbor',
  '{f} and {f2} clash in {c}',
];

const TRAVEL_EVENTS=[
  {t:'MASSIVE STORM',d:'Dark clouds gather on the horizon!',ch:['Brave the storm','Seek shelter','Navigate around'],
   out:{0:{dmg:[5,25],fuel:[3,10]},1:{time:[1,3]},2:{skill:'nav',ok:40,ok_d:{fuel:[5,15]},fail_d:{dmg:[10,20],fuel:[3,8]}}}},
  {t:'ENGINE FAILURE',d:'A loud grinding noise — the engine seized!',ch:['Repair it','Wait for rescue','Use spare parts'],
   out:{0:{skill:'eng',ok:35,ok_d:{},fail_d:{dmg:[10,30],fuel:[5,15]}},1:{time:[2,5],money:[50,200]},2:{money:[100,400]}}},
  {t:'HIDDEN TREASURE',d:'Something glints in the shallows!',ch:['Investigate','Mark location','Ignore'],
   out:{0:{money:[200,1500]},1:{money:[50,300]},2:{}}},
  {t:'PIRATES!',d:'A pirate ship approaches, black flag flying!',ch:['Fight them','Flee','Surrender cargo','Negotiate'],
   out:{0:{combat:2},1:{skill:'nav',ok:55,ok_d:{fuel:[5,20]},fail_d:{combat:2}},2:{lose:0.2},3:{skill:'intim',ok:50,ok_d:{},fail_d:{combat:2}}}},
  {t:'POLICE CHECKPOINT',d:'Coast guard signals you to stop!',ch:['Comply','Bribe them','Run'],
   out:{0:{skill:'smug',ok:30,ok_d:{},fail_d:{conf:true,heat:15,money:[200,800]}},1:{money:[100,500],heat:-5},2:{skill:'nav',ok:60,ok_d:{heat:10,fuel:[5,15]},fail_d:{dmg:[10,30],heat:25}}}},
  {t:'GANG AMBUSH',d:'Armed men emerge from the shadows!',ch:['Fight','Bribe them','Talk your way out'],
   out:{0:{combat:2},1:{money:[100,500],heat:-3},2:{skill:'intim',ok:45,ok_d:{},fail_d:{combat:1}}}},
  {t:'SMUGGLER CONTACT',d:"An encrypted message: 'Need goods delivered?'",ch:['Accept deal','Decline','Trace signal'],
   out:{0:{money:[500,2000],heat:[5,15]},1:{},2:{skill:'nav',ok:60,ok_d:{money:[200,800]},fail_d:{combat:1,heat:10}}}},
  {t:'DISTRESS SIGNAL',d:'A nearby vessel sends a distress call!',ch:['Help them','Ignore','Rob them'],
   out:{0:{money:[100,500]},1:{},2:{money:[300,1000],heat:15}}},
  {t:'GHOST SHIP',d:'A decrepit ship drifts silently toward you...',ch:['Board it','Flee','Fire warning shot'],
   out:{0:{money:[200,1000],dmg:[0,15]},1:{},2:{}}},
  {t:'FLOATING CARGO',d:'Crates floating in the water!',ch:['Salvage it','Leave it'],
   out:{0:{cargo:true},1:{}}},
  {t:'TREASURE MAP',d:'An old treasure map washes up!',ch:['Follow the map','Sell the map'],
   out:{0:{skill:'nav',ok:40,ok_d:{money:[1000,5000]},fail_d:{}},1:{money:[200,800]}}},
  {t:'MINEFIELD',d:'Floating mines ahead!',ch:['Navigate carefully','Reverse out'],
   out:{0:{skill:'nav',ok:55,ok_d:{},fail_d:{dmg:[20,50],fuel:[5,10]}},1:{fuel:[5,15],time:[1,2]}}},
  {t:'SHIP RACE',d:'A rival captain challenges you!',ch:['Accept the race','Decline'],
   out:{0:{skill:'nav',ok:50,ok_d:{money:[200,800]},fail_d:{fuel:[5,15]}},1:{}}},
];

const INVESTMENT_OPTIONS=[
  {n:'Government Bonds',desc:'Safe government-backed securities',min:1000,risk:'low',ret:.02,vol:.005},
  {n:'Trade Route Fund',desc:'Invest in established trade routes',min:2000,risk:'low',ret:.03,vol:.01},
  {n:'Shipping Company',desc:'Invest in a shipping company',min:5000,risk:'medium',ret:.05,vol:.03},
  {n:'Mining Venture',desc:'High-risk mining operation',min:3000,risk:'medium',ret:.06,vol:.05},
  {n:'Tech Startup',desc:'Invest in an emerging tech company',min:4000,risk:'high',ret:.10,vol:.08},
  {n:'Smuggling Ring',desc:'Invest in underground operations (illegal!)',min:2000,risk:'high',ret:.15,vol:.12},
];

const CREW_ROLES=['Navigator','Mechanic','Cook','Medic','Smuggler','Mercenary','Engineer','Lookout'];
const CREW_TRAITS=['Loyal','Greedy','Brave','Cowardly','Skilled','Clumsy','Charismatic','Ruthless'];
const CREW_FIRST=['Jack','Maria','Chen','Olga','Rashid','Yuki','Pierre','Amara','Viktor','Sofia'];
const CREW_LAST=['Blackwood','Stormborn','Ironside','Deepwater','Ravencrest','Ashford','Nightfall','Goldhand'];

const CRIME_TYPES=[
  {n:'Smuggling',heat:5,bounty:150,severity:1,rep:{merchants:5,police:-5}},
  {n:'Drug Trafficking',heat:15,bounty:600,severity:3,rep:{merchants:-10,police:-15,citizens:-10}},
  {n:'Piracy',heat:20,bounty:800,severity:4,rep:{merchants:-20,pirates:15,police:-25}},
  {n:'Weapons Trafficking',heat:12,bounty:500,severity:3,rep:{merchants:5,police:-10}},
  {n:'Counterfeiting',heat:8,bounty:250,severity:2,rep:{merchants:-5,police:-8}},
  {n:'Bribery',heat:3,bounty:100,severity:1,rep:{police:-3,gov:-5}},
  {n:'Extortion',heat:7,bounty:350,severity:2,rep:{citizens:-10,merchants:-5}},
  {n:'Armed Robbery',heat:15,bounty:500,severity:3,rep:{citizens:-15,police:-10}},
  {n:'Cargo Theft',heat:8,bounty:300,severity:2,rep:{merchants:-15}},
  {n:'Identity Fraud',heat:5,bounty:200,severity:2,rep:{gov:-10}},
  {n:'Money Laundering',heat:6,bounty:400,severity:2,rep:{gov:-8,merchants:3}},
  {n:'Black Market Dealing',heat:10,bounty:500,severity:3,rep:{police:-12,merchants:5}},
  {n:'Murder',heat:25,bounty:1200,severity:5,rep:{citizens:-30,police:-30}},
];

// ═══════════════════════════════════════════════════════════════
// UTILITY FUNCTIONS
// ═══════════════════════════════════════════════════════════════
const R=(a,b)=>Math.floor(Math.random()*(b-a+1))+a;
const RF=(a,b)=>Math.random()*(b-a)+a;
const pick=a=>a[R(0,a.length-1)];
const clamp=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
const fmt=n=>n.toLocaleString();
