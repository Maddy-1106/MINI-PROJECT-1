import os

source_path = r"c:\Users\Madhav\Desktop\MINI PROJECT\smart-livestock-dashboard.html"
target_path = r"c:\Users\Madhav\Desktop\MINI PROJECT\frontend\dashboard.html"

with open(source_path, "r", encoding="utf-8") as f:
    html = f.read()

parts = html.split("<script>")
head_and_body = parts[0]

js_content = """
const API_URL = window.location.origin;
let ws = null;
let chartInstances = {};
let animalsData = [];
let telemetryBuffer = [];
let alertsData = [];
const MAX_BUFFER = 100;

const statusMap = {
  healthy: ['badge-green','✅ Healthy'],
  warning: ['badge-amber','⚠️ Warning'],
  critical: ['badge-red','🚨 Critical']
};

document.addEventListener('DOMContentLoaded', () => {
    connectWebSocket();
    loadAnimals();
    loadAlerts();
    initAnalyticsCharts();
    renderProject();
    renderMap();
    setInterval(refreshData, 10000);
});

function showTab(t) {
  document.querySelectorAll('.section').forEach(s=>s.classList.remove('active'));
  document.querySelectorAll('nav button').forEach(b=>b.classList.remove('active'));
  document.getElementById('tab-'+t).classList.add('active');
  const tabs = ['dashboard','livestock','map','alerts','analytics','project'];
  document.querySelectorAll('nav button')[tabs.indexOf(t)].classList.add('active');
}

async function loadAnimals() {
    try {
        const resp = await fetch(`${API_URL}/api/animals`);
        animalsData = await resp.json();
        updateDashboard();
        renderTable();
        renderBattery();
    } catch(e) { console.error(e); }
}

async function loadAlerts() {
    try {
        const resp = await fetch(`${API_URL}/api/alerts?limit=50`);
        alertsData = await resp.json();
        document.getElementById("alertCount").textContent = alertsData.length;
        renderAlerts();
    } catch(e) { console.error(e); }
}

async function refreshData() {
    loadAnimals();
    loadAlerts();
}

function connectWebSocket() {
    const wsURL = `${API_URL.replace(/^http/, 'ws')}/ws/telemetry`;
    try {
        ws = new WebSocket(wsURL);
        ws.onopen = () => updateWSStatus(true);
        ws.onmessage = (event) => {
            const message = JSON.parse(event.data);
            if (message.type === "telemetry") {
                handleNewTelemetry(message.data);
            }
        };
        ws.onclose = () => { updateWSStatus(false); setTimeout(connectWebSocket, 3000); };
        ws.onerror = () => updateWSStatus(false);
    } catch (e) { updateWSStatus(false); }
}

function updateWSStatus(connected) {
    let status = document.getElementById("wsStatus");
    if(!status) {
        status = document.createElement("div");
        status.id = "wsStatus";
        status.style.cssText = "position:fixed;bottom:20px;right:20px;padding:10px 15px;border-radius:4px;font-size:12px;z-index:999;display:flex;align-items:center;gap:8px;";
        document.body.appendChild(status);
    }
    if (connected) {
        status.style.background = "rgba(34, 197, 94, 0.2)";
        status.style.border = "1px solid var(--green)";
        status.innerHTML = '<div style="width:8px;height:8px;border-radius:50%;background:var(--green);animation:pulse 2s infinite"></div> Live Updates Connected';
        document.getElementById('overallStatus').innerHTML = '<div class="status-dot"></div>System Online';
    } else {
        status.style.background = "rgba(239, 68, 68, 0.2)";
        status.style.border = "1px solid var(--red)";
        status.innerHTML = '<div style="width:8px;height:8px;border-radius:50%;background:var(--red);"></div> Live Updates Disconnected';
        document.getElementById('overallStatus').innerHTML = '<div class="status-dot" style="background:var(--red)"></div>Offline';
    }
}

function handleNewTelemetry(data) {
    telemetryBuffer.push(data);
    if (telemetryBuffer.length > MAX_BUFFER) telemetryBuffer.shift();
    updateDashboard();
    updateRealtimeCharts();
    renderTable();
    renderBattery();
}

function getLatestTelemetry(animalId) {
    return [...telemetryBuffer].reverse().find(t => t.animal_id === animalId);
}

function getHealthInfo(animalId) {
    const t = getLatestTelemetry(animalId);
    if (!t) return { status: 'healthy', temp: '-', hr: '-', battery: '-' };
    let status = 'healthy';
    if (t.temperature_c > 39.5) status = 'critical';
    else if (t.temperature_c > 39 || t.heart_rate > 100) status = 'warning';
    return { status, temp: t.temperature_c.toFixed(1), hr: t.heart_rate.toFixed(0), battery: t.battery_pct.toFixed(0) };
}

function updateDashboard() {
    let healthyCount = 0, warningCount = 0, criticalCount = 0;
    let sumTemp = 0, sumHR = 0, vitalsCount = 0;
    
    animalsData.forEach(a => {
        const info = getHealthInfo(a.id);
        if (info.status === 'healthy') healthyCount++;
        if (info.status === 'warning') warningCount++;
        if (info.status === 'critical') criticalCount++;
        if (info.temp !== '-') {
            sumTemp += parseFloat(info.temp);
            sumHR += parseInt(info.hr);
            vitalsCount++;
        }
    });

    // Need to set IDs on existing elements
    const cards = document.querySelectorAll('#tab-dashboard .stat-card .stat-value');
    if(cards.length >= 6) {
        cards[0].textContent = animalsData.length;
        cards[1].textContent = healthyCount;
        cards[2].textContent = warningCount;
        cards[3].textContent = criticalCount;
        if (vitalsCount > 0) {
            cards[4].textContent = (sumTemp / vitalsCount).toFixed(1) + "°";
            cards[5].textContent = (sumHR / vitalsCount).toFixed(0) + " bpm";
        }
    }
}

function renderTable() {
  const tbody = document.getElementById('livestockTable');
  tbody.innerHTML = animalsData.map((a, i) => {
    const info = getHealthInfo(a.id);
    const [cls, label] = statusMap[info.status];
    
    const tVal = info.temp !== '-' ? parseFloat(info.temp) : 0;
    const hVal = info.hr !== '-' ? parseInt(info.hr) : 0;

    const tempColor = tVal > 39.5 ? 'color:var(--red)' : tVal < 37.5 && tVal > 0 ? 'color:var(--blue)' : 'color:var(--green)';
    const hrColor = hVal > 100 ? 'color:var(--red)' : hVal > 80 ? 'color:var(--amber)' : 'color:var(--green)';
    
    return `<tr onclick="openDetail(${a.id})">
      <td style="color:var(--muted)">${a.tag}</td>
      <td style="font-weight:600">${a.name}</td>
      <td>${a.breed || '-'}</td>
      <td>${a.age ? a.age+' yrs' : '-'}</td>
      <td style="${tempColor};font-weight:600">${info.temp}°C</td>
      <td style="${hrColor};font-weight:600">${info.hr} bpm</td>
      <td>Active</td>
      <td><span class="badge ${cls}">${label}</span></td>
      <td style="color:var(--muted);font-size:12px">Live</td>
    </tr>`;
  }).join('');
}

function renderAlerts() {
    const alertList = document.getElementById('alertsList');
    if(alertList) {
        alertList.innerHTML = alertsData.map(a => `
            <div class="alert-item ${a.level === 'critical' ? 'crit' : a.level === 'warning' ? 'warn' : 'info'}">
              <div class="alert-icon">${a.level === 'critical'?'🚨':a.level === 'warning'?'⚠️':'ℹ️'}</div>
              <div class="alert-body">
                <div class="alert-title">${a.message} (Animal: ${a.animal_id})</div>
                <div class="alert-meta">${new Date(a.timestamp).toLocaleString()}</div>
              </div>
            </div>`).join('');
    }

    const recentAlerts = document.getElementById('recentAlerts');
    if(recentAlerts) {
        recentAlerts.innerHTML = alertsData.slice(0,3).map(a=>`
            <div class="alert-item ${a.level === 'critical' ? 'crit' : a.level === 'warning' ? 'warn' : 'info'}" style="margin-bottom:8px">
              <div class="alert-icon" style="font-size:16px">${a.level === 'critical'?'🚨':a.level === 'warning'?'⚠️':'ℹ️'}</div>
              <div class="alert-body">
                <div class="alert-title" style="font-size:13px">${a.message}</div>
                <div class="alert-meta">${new Date(a.timestamp).toLocaleTimeString()}</div>
              </div>
            </div>`).join('');
    }
}

function renderBattery() {
  const container = document.getElementById('batteryStatus');
  if(!container) return;
  container.innerHTML = animalsData.map(a => {
      const info = getHealthInfo(a.id);
      const bat = info.battery !== '-' ? parseInt(info.battery) : 100;
      return `
        <div style="margin-bottom:10px">
          <div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px">
            <span>${a.name} (${a.tag})</span>
            <span style="color:${bat<50?'var(--amber)':bat<25?'var(--red)':'var(--green)'}">${bat}%</span>
          </div>
          <div class="progress-bar"><div class="progress-fill" style="width:${bat}%;background:${bat<25?'var(--red)':bat<50?'var(--amber)':'var(--green)'}"></div></div>
        </div>`;
  }).join('');
}

async function openDetail(animalId) {
    const a = animalsData.find(x => x.id === animalId);
    if(!a) return;
    
    document.getElementById('livestockList').style.display='none';
    const det = document.getElementById('animalDetail');
    det.classList.add('open');
    document.getElementById('detailName').textContent = `${a.name} (${a.tag})`;
    document.getElementById('detailSub').textContent = `${a.breed||'-'} · ${a.age?a.age+' yrs':'-'} · Active`;

    const info = getHealthInfo(a.id);
    const vClass = info.status==='critical'?'crit':info.status==='warning'?'warn':'ok';
    const bat = info.battery !== '-' ? parseInt(info.battery) : 100;
    const temp = info.temp !== '-' ? parseFloat(info.temp) : 0;
    const hr = info.hr !== '-' ? parseInt(info.hr) : 0;
    
    const [cls, label] = statusMap[info.status] || statusMap['healthy'];

    document.getElementById('detailVitals').innerHTML = `
        <div class="vital-chip ${temp>39.5?'crit':temp>39?'warn':'ok'}"><div class="vv">${info.temp}°C</div><div class="vl">Body Temp</div></div>
        <div class="vital-chip ${hr>100?'crit':hr>80?'warn':'ok'}"><div class="vv">${info.hr} bpm</div><div class="vl">Heart Rate</div></div>
        <div class="vital-chip ok"><div class="vv">Active</div><div class="vl">Activity</div></div>
        <div class="vital-chip ${bat<25?'crit':bat<50?'warn':'ok'}"><div class="vv">${info.battery}%</div><div class="vl">Battery</div></div>
        <div class="vital-chip ${vClass}"><div class="vv"><span class="badge ${cls}">${label}</span></div><div class="vl">Health Status</div></div>
    `;

    document.getElementById('aiAnalysis').innerHTML = info.status==='critical' ?
        `<div class="alert-item crit"><div class="alert-icon">🚨</div><div class="alert-body"><div class="alert-title">Critical Anomaly Detected</div><div class="alert-meta">Elevated vitals. Check immediately.</div></div></div>` :
        info.status==='warning' ?
        `<div class="alert-item warn"><div class="alert-icon">⚠️</div><div class="alert-body"><div class="alert-title">Mild Anomaly Detected</div><div class="alert-meta">Slight elevation in vitals. Monitor closely.</div></div></div>` :
        `<div class="alert-item info"><div class="alert-icon">✅</div><div class="alert-body"><div class="alert-title">No Anomalies Detected</div><div class="alert-meta">All vitals within normal parameters.</div></div></div>`;

    try {
        const resp = await fetch(`${API_URL}/api/animals/${animalId}/telemetry?hours=24`);
        const history = await resp.json();
        const labels = history.map(t => new Date(t.timestamp).toLocaleTimeString());
        const temps = history.map(t => t.temperature_c);
        const hrs = history.map(t => t.heart_rate);

        if(chartInstances.detailTemp) chartInstances.detailTemp.destroy();
        if(chartInstances.detailHR) chartInstances.detailHR.destroy();

        chartInstances.detailTemp = makeLineChart('detailTempChart', labels.slice(-20), temps.slice(-20), '°C', 'rgba(34,197,94,0.8)', 'rgba(34,197,94,0.1)');
        chartInstances.detailHR = makeLineChart('detailHRChart', labels.slice(-20), hrs.slice(-20), ' bpm', 'rgba(239,68,68,0.8)', 'rgba(239,68,68,0.1)');
    } catch(e) { console.error(e); }
}

function closeDetail() {
  document.getElementById('livestockList').style.display='block';
  document.getElementById('animalDetail').classList.remove('open');
}

const chartDefaults = {
  responsive: true, maintainAspectRatio: false,
  plugins: { legend: { display: false } },
  scales: {
    x: { display: false },
    y: { grid: { color:'rgba(255,255,255,0.05)' }, ticks:{ color:'#94a3b8', font:{size:10} } }
  }
};

function makeLineChart(id, labels, data, unit, borderColor, bgColor) {
  return new Chart(document.getElementById(id), {
    type:'line',
    data:{ labels, datasets:[{ data, borderColor, backgroundColor:bgColor, borderWidth:2, fill:true, tension:0.4, pointRadius:2 }] },
    options:{ ...chartDefaults, scales: { x: { display: true, ticks: { maxTicksLimit: 6, color: '#94a3b8' } }, y: chartDefaults.scales.y } }
  });
}

function updateRealtimeCharts() {
    if(telemetryBuffer.length === 0) return;
    const recent = telemetryBuffer.slice(-20);
    const labels = recent.map(t => new Date(t.timestamp).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'}));
    const temps = recent.map(t => t.temperature_c);
    const hrs = recent.map(t => t.heart_rate);

    if(chartInstances.temp) {
       chartInstances.temp.data.labels = labels;
       chartInstances.temp.data.datasets[0].data = temps;
       chartInstances.temp.update();
    } else {
       chartInstances.temp = makeLineChart('tempChart', labels, temps, '°C', 'rgba(34,197,94,0.8)', 'rgba(34,197,94,0.08)');
    }
    
    if(chartInstances.hr) {
       chartInstances.hr.data.labels = labels;
       chartInstances.hr.data.datasets[0].data = hrs;
       chartInstances.hr.update();
    } else {
       chartInstances.hr = makeLineChart('hrChart', labels, hrs, ' bpm', 'rgba(239,68,68,0.8)', 'rgba(239,68,68,0.08)');
    }
}

function makeBarChart(id, labels, data, color) {
  return new Chart(document.getElementById(id), {
    type:'bar',
    data:{ labels, datasets:[{ data, backgroundColor:color, borderRadius:4 }] },
    options:{ ...chartDefaults, scales: { x: { display: true, ticks: { color: '#94a3b8' } }, y: chartDefaults.scales.y } }
  });
}

function initAnalyticsCharts() {
  const days = ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];
  const wt = days.map(()=>(38.5+((Math.random()-0.5)*0.6)).toFixed(1));
  const whr = days.map(()=>Math.round(68+((Math.random()-0.5)*10)));
  makeBarChart('weekTempChart', days, wt, 'rgba(34,197,94,0.7)');
  makeBarChart('weekHRChart', days, whr, 'rgba(59,130,246,0.7)');
}

function renderMap() {
  const map = document.getElementById('farmMap');
  const pins = [
    {x:25,y:40,color:'var(--green)',name:'Daisy'},{x:50,y:55,color:'var(--red)',name:'Molly'},
    {x:78,y:20,color:'var(--amber)',name:'Bessie'},{x:35,y:70,color:'var(--amber)',name:'Rosie'},
    {x:60,y:38,color:'var(--green)',name:'Clover'},{x:15,y:60,color:'var(--green)',name:'Luna'},
    {x:45,y:25,color:'var(--green)',name:'Bella'},{x:70,y:65,color:'var(--green)',name:'Stella'},
  ];

  const gf = document.createElement('div');
  gf.className='geofence';
  gf.style.cssText='width:70%;height:75%;top:12%;left:15%;';
  map.appendChild(gf);

  pins.forEach(p=>{
    const pin = document.createElement('div');
    pin.className='animal-pin';
    pin.style.cssText=`background:${p.color};top:${p.y}%;left:${p.x}%;`;
    pin.title=p.name;
    pin.innerHTML=`<div class="pin-label">${p.name}</div>`;
    map.appendChild(pin);
  });
}

function renderProject() {
  const phases = [
    { name:'Planning & Research', tasks:5, done:5, status:'done' },
    { name:'Hardware Development', tasks:7, done:7, status:'done' },
    { name:'Firmware Development', tasks:6, done:3, status:'active' },
    { name:'Backend Development', tasks:7, done:2, status:'active' },
    { name:'Database Design', tasks:5, done:2, status:'active' },
    { name:'Frontend Development', tasks:7, done:0, status:'todo' },
    { name:'AI Integration', tasks:5, done:0, status:'todo' },
    { name:'Testing & Validation', tasks:6, done:0, status:'todo' },
    { name:'Deployment', tasks:5, done:0, status:'todo' },
    { name:'Documentation & Review', tasks:6, done:0, status:'todo' },
  ];
  document.getElementById('phaseList').innerHTML = `<div class="card-title"><span>🚦</span> Phase Progress</div>` +
    phases.map((p,i)=>`
    <div class="phase">
      <div class="phase-num ${p.status}">${i+1}</div>
      <div style="flex:1">
        <div class="phase-name">${p.name}</div>
        <div class="phase-tasks">${p.done}/${p.tasks} tasks complete</div>
        <div class="progress-bar" style="margin-top:4px"><div class="progress-fill" style="width:${p.tasks?Math.round(p.done/p.tasks*100):0}%;background:${p.status==='done'?'var(--green)':p.status==='active'?'var(--amber)':'var(--border)'}"></div></div>
      </div>
    </div>`).join('');

  const sprintItems = [
    {done:true, text:'Set up ESP32 microcontroller'},
    {done:true, text:'Connect temperature sensor'},
    {done:true, text:'Connect heart rate sensor'},
    {done:false, text:'Implement MQTT communication'},
    {done:false, text:'Create Node.js server'},
    {done:true, text:'Design animals & telemetry tables'},
    {done:true, text:'Build REST APIs'},
  ];
  document.getElementById('sprintTasks').innerHTML = `<div class="card-title"><span>⚡</span> Sprint Items</div>` +
    sprintItems.map(t=>`
    <div style="display:flex;align-items:center;gap:10px;padding:8px 0;border-bottom:1px solid var(--border);font-size:14px">
      <span style="font-size:16px">${t.done?'✅':'⬜'}</span>
      <span style="${t.done?'text-decoration:line-through;color:var(--muted)':''}">${t.text}</span>
    </div>`).join('');
}
</script>
</body>
</html>
"""

full = head_and_body + "<script>\n" + js_content

with open(target_path, "w", encoding="utf-8") as f:
    f.write(full)

print("Merged successfully!")
