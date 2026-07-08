import os
import sys
import json
from collections import defaultdict, Counter
from datetime import datetime

all_entries = defaultdict(list)

for file in os.listdir("splits"):
    if file.endswith(".comb"):
        with open(f"splits/{file}", 'r') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                user, timestamps = line.split('\t', 1)
                for ts in timestamps.split(','):
                    all_entries[user].append(ts.strip())

sorted_users = sorted(all_entries.items(), key=lambda x: len(x[1]), reverse=True)

# ── resultado.txt (texto) ──────────────────────────────────────────────────
with open("resultado.txt", 'w', encoding='utf-8') as out:
    header = "=" * 72
    out.write(header + "\n")
    out.write("  MAPREDUCE - REPORTE DE ACCESOS FUERA DE HORARIO LABORAL\n")
    out.write("  Periodo analizado: 2025-07-20 al 2025-07-26 | Horario: 08:00 - 18:00\n")
    out.write(header + "\n\n")

    for user, timestamps in sorted_users:
        s = sorted(timestamps)
        out.write(f"  {user.upper()}\n")
        out.write(f"  {'─' * 50}\n")
        out.write(f"  Total accesos fuera de horario: {len(timestamps)}\n")
        out.write(f"  Detalle de fechas y horas:\n")
        for i, ts in enumerate(s, 1):
            out.write(f"    {i:2d}. {ts}\n")
        hour_counts = Counter(datetime.strptime(ts, "%Y-%m-%d %H:%M:%S").hour for ts in s)
        peak_hour = hour_counts.most_common(1)[0][0] if hour_counts else "-"
        out.write(f"  Hora mas frecuente de infraccion: {peak_hour:02d}:00\n\n")

    out.write(header + "\n")
    out.write("  ESTADISTICAS GLOBALES\n")
    out.write(header + "\n\n")
    total = sum(len(ts) for _, ts in sorted_users)
    n_users = len(sorted_users)
    avg = total / n_users if n_users else 0
    out.write(f"  Total de accesos fuera de horario:  {total:4d}\n")
    out.write(f"  Usuarios que infringieron:          {n_users:4d}\n")
    out.write(f"  Promedio de infracciones/usuario:   {avg:6.1f}\n\n")
    out.write(f"  RANKING DE USUARIOS\n")
    max_c = max((len(ts) for _, ts in sorted_users), default=0)
    bar_max = 30
    for user, timestamps in sorted_users:
        bar_len = int((len(timestamps) / max_c) * bar_max) if max_c else 0
        bar = "▓" * bar_len
        pct = (len(timestamps) / total) * 100
        out.write(f"  {user:8s} | {len(timestamps):2d} ({pct:5.1f}%) {bar}\n")
    out.write("\n" + "=" * 72 + "\n")
    out.write("  Generado con pipeline MapReduce (Split -> Map -> Combine -> Reduce)\n")
    out.write("=" * 72 + "\n")

# ── datos para graficas ────────────────────────────────────────────────────
dias_spanish = {0:'Lunes',1:'Martes',2:'Miercoles',3:'Jueves',
                4:'Viernes',5:'Sabado',6:'Domingo'}
dias_orden = ['Lunes','Martes','Miercoles','Jueves','Viernes','Sabado','Domingo']

user_names  = [u for u, _ in sorted_users]
user_counts = [len(ts) for _, ts in sorted_users]
user_pcts   = [round(c / total * 100, 1) for c in user_counts]

dia_counts = Counter()
hora_counts = Counter()
usuario_dia = defaultdict(Counter)
for user, ts_list in sorted_users:
    for ts in ts_list:
        dt = datetime.strptime(ts, "%Y-%m-%d %H:%M:%S")
        dia_counts[dias_spanish[dt.weekday()]] += 1
        hora_counts[dt.hour] += 1
        usuario_dia[user][dias_spanish[dt.weekday()]] += 1

dia_labels = [d for d in dias_orden if d in dia_counts]
dia_vals   = [dia_counts[d] for d in dia_labels]
hora_labels = [f"{h:02d}:00" for h in range(24)]
hora_vals   = [hora_counts.get(h, 0) for h in range(24)]

colores = ['#FF6384','#36A2EB','#FFCE56','#4BC0C0','#9966FF',
           '#FF9F40','#C9CBCF','#7BC225','#E83E8C','#20C997']

# ── tabla de horas por usuario ──
user_peak = []
for user, ts_list in sorted_users:
    hc = Counter(datetime.strptime(ts, "%Y-%m-%d %H:%M:%S").hour for ts in ts_list)
    peak = hc.most_common(1)[0]
    user_peak.append({'user': user, 'peak_hour': f"{peak[0]:02d}:00", 'peak_count': peak[1]})

# ── JSON data ──
js = {
    'userNames':  user_names,
    'userCounts': user_counts,
    'userPcts':   user_pcts,
    'diaLabels':  dia_labels,
    'diaVals':    dia_vals,
    'horaLabels': hora_labels,
    'horaVals':   hora_vals,
    'colores':    colores,
    'userPeak':   user_peak,
    'stacked':    [{'label': u, 'data': [usuario_dia[u].get(d, 0) for d in dia_labels],
                    'backgroundColor': colores[i % len(colores)]}
                   for i, u in enumerate(user_names)]
}

html = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>MapReduce - Reporte de Accesos Fuera de Horario</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Segoe UI',Tahoma,sans-serif;background:#0f172a;color:#e2e8f0}
.header{background:linear-gradient(135deg,#1e293b 0%,#0f172a 100%);border-bottom:3px solid #38bdf8;padding:30px 40px;text-align:center}
.header h1{font-size:1.8rem;color:#38bdf8;margin-bottom:5px}
.header p{color:#94a3b8;font-size:.95rem}
.container{max-width:1200px;margin:30px auto;padding:0 20px}
.stats-row{display:flex;gap:15px;margin-bottom:30px;flex-wrap:wrap}
.stat-card{flex:1;min-width:180px;background:#1e293b;border-radius:12px;padding:20px;text-align:center;border:1px solid #334155;transition:transform .2s}
.stat-card:hover{transform:translateY(-3px);border-color:#38bdf8}
.stat-card .num{font-size:2.2rem;font-weight:700;color:#38bdf8}
.stat-card .label{font-size:.85rem;color:#94a3b8;margin-top:5px}
.charts{display:grid;grid-template-columns:1fr 1fr;gap:20px}
.chart-box{background:#1e293b;border-radius:12px;padding:20px;border:1px solid #334155}
.chart-box h3{color:#38bdf8;font-size:1rem;margin-bottom:15px;border-bottom:1px solid #334155;padding-bottom:8px}
.chart-box canvas{width:100%!important}
.full{grid-column:1/-1}
table{width:100%;border-collapse:collapse;margin-top:10px}
th,td{padding:10px 14px;text-align:left;border-bottom:1px solid #334155}
th{color:#38bdf8;font-weight:600;font-size:.85rem;text-transform:uppercase}
td{font-size:.9rem}
tr:hover td{background:rgba(56,189,248,.05)}
.badge{background:#38bdf8;color:#0f172a;padding:3px 10px;border-radius:20px;font-size:.75rem;font-weight:700}
.footer{text-align:center;padding:30px;color:#475569;font-size:.8rem;border-top:1px solid #1e293b;margin-top:40px}
@media(max-width:800px){.charts{grid-template-columns:1fr}}
</style>
</head>
<body>
<div class="header">
  <h1>MAPREDUCE - ACCESOS FUERA DE HORARIO LABORAL</h1>
  <p>Periodo: 2025-07-20 al 2025-07-26 | Horario laboral: 08:00 - 18:00 | Pipeline: Split &rarr; Map &rarr; Combine &rarr; Reduce</p>
</div>
<div class="container">
  <div class="stats-row">
    <div class="stat-card"><div class="num">""" + str(total) + """</div><div class="label">Infracciones totales</div></div>
    <div class="stat-card"><div class="num">""" + str(n_users) + """</div><div class="label">Usuarios involucrados</div></div>
    <div class="stat-card"><div class="num">""" + f"{avg:.1f}" + """</div><div class="label">Promedio / usuario</div></div>
    <div class="stat-card"><div class="num">7</div><div class="label">Dias analizados</div></div>
  </div>
  <div class="charts">
    <div class="chart-box"><h3>Infracciones por Usuario</h3><canvas id="chartBar"></canvas></div>
    <div class="chart-box"><h3>Distribucion Porcentual</h3><canvas id="chartPie"></canvas></div>
    <div class="chart-box"><h3>Infracciones por Dia de la Semana</h3><canvas id="chartDias"></canvas></div>
    <div class="chart-box"><h3>Infracciones por Hora del Dia</h3><canvas id="chartHoras"></canvas></div>
    <div class="chart-box full"><h3>Accesos Fuera de Horario por Dia y Usuario</h3><canvas id="chartStacked"></canvas></div>
    <div class="chart-box full">
      <h3>Tabla Detallada de Usuarios</h3>
      <table>
        <thead><tr><th>#</th><th>Usuario</th><th>Infracciones</th><th>% del total</th><th>Hora mas frecuente</th></tr></thead>
        <tbody id="tablaUsuarios"></tbody>
      </table>
    </div>
  </div>
</div>
<div class="footer">
  Generado con pipeline MapReduce (Split &rarr; Map &rarr; Combine &rarr; Reduce) | Graficas: Chart.js | Docker + Python
</div>
<script>
""" + """
const D = """ + json.dumps(js) + """;
Chart.defaults.color = '#94a3b8';
Chart.defaults.borderColor = '#334155';

new Chart(document.getElementById('chartBar'), {
  type: 'bar',
  data: { labels: D.userNames,
          datasets: [{ label: 'Infracciones', data: D.userCounts,
                       backgroundColor: D.colores.slice(0,D.userNames.length),
                       borderWidth:0, borderRadius:6 }] },
  options: { responsive:true, plugins:{ legend:{display:false} },
             scales:{ y:{ beginAtZero:true, grid:{color:'#1e293b'} },
                      x:{ grid:{display:false} } } }
});

new Chart(document.getElementById('chartPie'), {
  type: 'doughnut',
  data: { labels: D.userNames,
          datasets: [{ data: D.userPcts, backgroundColor: D.colores.slice(0,D.userNames.length),
                       borderWidth:2, borderColor:'#1e293b' }] },
  options: { responsive:true, plugins:{ legend:{position:'right'} } }
});

new Chart(document.getElementById('chartDias'), {
  type: 'bar',
  data: { labels: D.diaLabels,
          datasets: [{ label: 'Infracciones', data: D.diaVals,
                       backgroundColor: '#36A2EB', borderWidth:0, borderRadius:6 }] },
  options: { responsive:true, plugins:{ legend:{display:false} },
             scales:{ y:{ beginAtZero:true, grid:{color:'#1e293b'} },
                      x:{ grid:{display:false} } } }
});

new Chart(document.getElementById('chartHoras'), {
  type: 'bar',
  data: { labels: D.horaLabels,
          datasets: [{ label: 'Infracciones', data: D.horaVals,
                       backgroundColor: D.horaVals.map(v => v>=5?'#FF6384':v>=3?'#FFCE56':v>0?'#4BC0C0':'#334155'),
                       borderWidth:0, borderRadius:4 }] },
  options: { responsive:true, plugins:{ legend:{display:false} },
             scales:{ y:{ beginAtZero:true, grid:{color:'#1e293b'} },
                      x:{ grid:{display:false}, ticks:{maxRotation:45} } } }
});

new Chart(document.getElementById('chartStacked'), {
  type: 'bar',
  data: { labels: D.diaLabels, datasets: D.stacked },
  options: { responsive:true, plugins:{ legend:{position:'top'} },
             scales:{ x:{ stacked:true, grid:{display:false} },
                      y:{ stacked:true, beginAtZero:true, grid:{color:'#1e293b'} } } }
});

const tbody = document.getElementById('tablaUsuarios');
D.userNames.forEach((u,i) => {
  const tr = document.createElement('tr');
  tr.innerHTML = '<td>'+(i+1)+'</td><td><strong>'+u+'</strong></td>'
    + '<td><span class="badge">'+D.userCounts[i]+'</span></td>'
    + '<td>'+D.userPcts[i]+'%</td>'
    + '<td>'+D.userPeak[i].peak_hour+' ('+D.userPeak[i].peak_count+' veces)</td>';
  tbody.appendChild(tr);
});
</script>
</body>
</html>"""

with open("reporte.html", 'w', encoding='utf-8') as f:
    f.write(html)

sys.stdout.reconfigure(encoding='utf-8') if hasattr(sys.stdout, 'reconfigure') else None
with open("resultado.txt", 'r', encoding='utf-8') as r:
    sys.stdout.write(r.read())
print("\n[OK] Reporte grafico generado: reporte.html")
