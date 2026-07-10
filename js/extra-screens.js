// ═══════════════════════════════════════════════════════════════
// NARCO LIFE — Additional Screens
// Route Planner, Market Intelligence
// ═══════════════════════════════════════════════════════════════

function renderRoutePlanner(){
  const p=G.player,c=G.world[p.currentCity];
  // Find profitable routes from current city
  const routes=[];
  G.world.forEach((dest,i)=>{
    if(i===p.currentCity)return;
    const days=c.connections[i]||Math.max(1,Math.round(Math.sqrt((c.mx-dest.mx)**2+(c.my-dest.my)**2)/60));
    const fuelCost=days*3;
    if(p.fuel<fuelCost)return;
    
    // Calculate profit potential (limited by cargo capacity)
    let profit=0;
    let cargoCap=p.cargoMax-Object.values(p.cargo).reduce((a,b)=>a+b,0);
    const productProfits=[];
    Object.keys(c.prices).forEach(pname=>{
      const buyHere=calcBuy(c,pname);
      const sellThere=calcSell(dest,pname);
      if(sellThere>buyHere){
        productProfits.push({margin:sellThere-buyHere,name:pname});
      }
    });
    productProfits.sort((a,b)=>b.margin-a.margin);
    productProfits.forEach(pp=>{
      if(cargoCap<=0)return;
      profit+=pp.margin;
      cargoCap--;
    });
    if(profit>0)routes.push({dest:i,name:dest.name,days,fuelCost,profit,region:dest.region,economy:dest.economy});
  });
  routes.sort((a,b)=>(b.profit/b.fuelCost)-(a.profit/a.fuelCost));
  
  return`<div class="animate-in">
    <div class="card-header" style="font-size:16px;margin-bottom:12px">🗺️ ROUTE PLANNER — ${c.name}</div>
    <div style="font-size:11px;color:var(--text2);margin-bottom:8px">Most profitable trading routes from your current location</div>
    <div style="max-height:calc(100vh - 240px);overflow-y:auto">
    <table class="tbl"><thead><tr><th>#</th><th>Destination</th><th>Region</th><th>Days</th><th>Fuel</th><th>Profit</th><th>Profit/Fuel</th><th></th></tr></thead><tbody>
    ${routes.slice(0,15).map((r,i)=>{
      const profitPerFuel=Math.round(r.profit/r.fuelCost);
      const profitColor=profitPerFuel>100?'var(--green)':profitPerFuel>50?'var(--yellow)':'var(--text2)';
      const canTravel=p.fuel>=r.fuelCost;
      return`<tr${!canTravel?' style="opacity:.5"':''}>
        <td style="color:var(--cyan)">${i+1}</td>
        <td>${r.name}</td>
        <td style="color:var(--text2)">${r.region}</td>
        <td>${r.days}d</td>
        <td style="color:var(--red)">${r.fuelCost}</td>
        <td style="color:var(--green)">$${fmt(r.profit)}</td>
        <td style="color:${profitColor}">${profitPerFuel}/fuel</td>
        <td>${canTravel?`<button class="btn btn-sm btn-green" onclick="doTravel(${r.dest})">Go</button>`:'<span style="color:var(--red);font-size:10px">No fuel</span>'}</td>
      </tr>`;
    }).join('')}
    </tbody></table></div>
    ${routes.length===0?'<div style="color:var(--text3);padding:20px;text-align:center">No profitable routes found from here.</div>':''}
  </div>`;
}

function renderMarketIntelligence(){
  const p=G.player;
  // Find best prices for each product across all cities
  const intelligence=[];
  PRODUCTS.filter(pr=>pr.leg).forEach(pr=>{
    let bestBuy={city:'',price:Infinity};
    let bestSell={city:'',price:0};
    G.world.forEach((c,i)=>{
      if(!(pr.n in c.prices))return;
      const buy=calcBuy(c,pr.n);
      const sell=calcSell(c,pr.n);
      if(buy<bestBuy.price)bestBuy={city:c.name,price:buy,id:i};
      if(sell>bestSell.price)bestSell={city:c.name,price:sell,id:i};
    });
    if(bestBuy.price<Infinity&&bestSell.price>0){
      intelligence.push({
        name:pr.n,category:pr.c,
        bestBuy,bestSell,
        profitMargin:bestSell.price-bestBuy.price
      });
    }
  });
  intelligence.sort((a,b)=>b.profitMargin-a.profitMargin);
  
  return`<div class="animate-in">
    <div class="card-header" style="font-size:16px;margin-bottom:12px">💡 MARKET INTELLIGENCE</div>
    <div style="font-size:11px;color:var(--text2);margin-bottom:8px">Best buy/sell prices across all cities</div>
    <div style="max-height:calc(100vh - 240px);overflow-y:auto">
    <table class="tbl"><thead><tr><th>Product</th><th>Category</th><th>Best Buy</th><th>City</th><th>Best Sell</th><th>City</th><th>Margin</th></tr></thead><tbody>
    ${intelligence.slice(0,30).map(i=>{
      const marginColor=i.profitMargin>500?'var(--green)':i.profitMargin>200?'var(--yellow)':'var(--text2)';
      return`<tr>
        <td>${i.name}</td>
        <td style="color:var(--text2)">${i.category}</td>
        <td style="color:var(--green)">$${fmt(i.bestBuy.price)}</td>
        <td style="color:var(--cyan);font-size:10px">${i.bestBuy.city}</td>
        <td style="color:var(--green)">$${fmt(i.bestSell.price)}</td>
        <td style="color:var(--cyan);font-size:10px">${i.bestSell.city}</td>
        <td style="color:${marginColor}">$${fmt(i.profitMargin)}</td>
      </tr>`;
    }).join('')}
    </tbody></table></div>
  </div>`;
}
