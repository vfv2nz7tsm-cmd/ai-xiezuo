// ── 运营看板 ──────────────────────────────────────────
pages.ops = {
  async render(area, api) {
    const today = new Date().toISOString().slice(0, 10);
    const d30 = new Date(); d30.setDate(d30.getDate()-29);
    const start30 = d30.toISOString().slice(0,10);
    area.innerHTML = `
<div class="p-6 max-w-[1400px] mx-auto flex flex-col gap-4">
  <div class="flex items-center justify-between">
    <h1 class="text-lg font-bold text-primary flex items-center gap-2"><span class="ms fill">analytics</span>运营看板</h1>
    <button onclick="window._ops.load()" class="flex items-center gap-1 px-3 py-1.5 rounded bg-primary text-on-primary text-sm hover:bg-primary-container transition-colors">
      <span class="ms text-[16px]">refresh</span>刷新
    </button>
  </div>

  <!-- 日期选择 -->
  <div class="bg-surface-container-lowest border border-border-subtle rounded-lg p-4 flex flex-wrap gap-3 items-center">
    <div class="flex gap-1">
      <button data-ops-days="7" onclick="window._ops.setQuick(7)" class="px-3 py-1.5 rounded text-xs border border-border-subtle hover:bg-surface-container-high text-on-surface-variant transition-colors">近7天</button>
      <button data-ops-days="30" onclick="window._ops.setQuick(30)" class="px-3 py-1.5 rounded text-xs border border-primary bg-primary text-on-primary transition-colors">近30天</button>
    </div>
    <input type="date" id="ops-start" value="${start30}" onchange="window._ops.load()" class="border border-border-subtle rounded px-2 py-1.5 text-xs bg-surface-container-lowest focus:outline-none focus:border-primary">
    <span class="text-xs text-text-muted">至</span>
    <input type="date" id="ops-end" value="${today}" onchange="window._ops.load()" class="border border-border-subtle rounded px-2 py-1.5 text-xs bg-surface-container-lowest focus:outline-none focus:border-primary">
    <span id="ops-status" class="text-xs text-text-muted ml-auto">加载中…</span>
  </div>

  <!-- KPI -->
  <div class="grid grid-cols-2 md:grid-cols-4 gap-3" id="ops-kpis">
    ${['总营收','消课金额','新签营收','数据质量'].map((l,i)=>`
    <div class="bg-surface-container-lowest border border-border-subtle rounded-lg p-4">
      <div class="text-xs text-text-muted mb-1">${l}</div>
      <div class="text-xl font-bold text-primary tabular-nums" id="ops-kpi-${i}">—</div>
    </div>`).join('')}
  </div>

  <!-- 两列 -->
  <div class="grid grid-cols-1 lg:grid-cols-2 gap-4">
    <!-- 质量问题 -->
    <div class="bg-surface-container-lowest border border-border-subtle rounded-lg overflow-hidden">
      <div class="p-3 border-b border-border-subtle flex items-center justify-between">
        <span class="text-sm font-semibold text-on-surface">数据质量问题</span>
        <div class="flex gap-2">
          <select id="ops-quality-status" onchange="window._ops.loadQuality()" class="border border-border-subtle rounded px-2 py-1 text-xs bg-surface-container-lowest focus:outline-none">
            <option value="open">待处理</option>
            <option value="resolved">已处理</option>
          </select>
        </div>
      </div>
      <div id="ops-quality-list" class="divide-y divide-border-subtle min-h-[160px]">
        <div class="p-4 text-xs text-text-muted text-center py-12">加载中…</div>
      </div>
    </div>
    <!-- 员工排行 -->
    <div class="bg-surface-container-lowest border border-border-subtle rounded-lg overflow-hidden">
      <div class="p-3 border-b border-border-subtle">
        <span class="text-sm font-semibold text-on-surface">员工营收排行</span>
      </div>
      <div id="ops-staff-rank" class="p-4 flex flex-col gap-2 min-h-[160px]">
        <div class="text-xs text-text-muted text-center py-8">加载中…</div>
      </div>
    </div>
  </div>

  <!-- 漏斗 -->
  <div class="bg-surface-container-lowest border border-border-subtle rounded-lg overflow-hidden">
    <div class="p-3 border-b border-border-subtle">
      <span class="text-sm font-semibold text-on-surface">转化漏斗</span>
    </div>
    <div id="ops-funnel" class="p-4 flex flex-col gap-2 min-h-[100px]">
      <div class="text-xs text-text-muted text-center py-8">加载中…</div>
    </div>
  </div>
</div>`;

    const fmtMoney = v => v>=10000 ? `¥${(v/10000).toFixed(1)}w` : `¥${Math.round(v).toLocaleString()}`;
    const esc = s => String(s??'').replace(/&/g,'&amp;').replace(/</g,'&lt;');
    const $ = id => document.getElementById(id);

    window._ops = {
      setQuick(days) {
        const d = new Date(); d.setDate(d.getDate()-days+1);
        $('ops-start').value = d.toISOString().slice(0,10);
        $('ops-end').value = new Date().toISOString().slice(0,10);
        document.querySelectorAll('[data-ops-days]').forEach(b => {
          const active = Number(b.dataset.opsDays)===days;
          b.className = active
            ? 'px-3 py-1.5 rounded text-xs border border-primary bg-primary text-on-primary transition-colors'
            : 'px-3 py-1.5 rounded text-xs border border-border-subtle hover:bg-surface-container-high text-on-surface-variant transition-colors';
        });
        this.load();
      },
      async load() {
        const start=$('ops-start').value, end=$('ops-end').value;
        $('ops-status').textContent='刷新中…';
        try {
          const [analytics, staff] = await Promise.allSettled([
            api.get('/api/analytics', {start,end}),
            api.get('/api/staff/ranking', {start,end})
          ]);
          if (analytics.status==='fulfilled') {
            const d = analytics.value;
            const vals = [fmtMoney(d.total_revenue||0), fmtMoney(d.total_consume||0), fmtMoney(d.new_revenue||0), `${d.quality_score||'—'}`];
            vals.forEach((v,i)=>{ const el=$(`ops-kpi-${i}`); if(el) el.textContent=v; });
          }
          if (staff.status==='fulfilled') renderStaff(staff.value);
          await this.loadQuality();
          await this.loadFunnel();
          $('ops-status').textContent=`更新于 ${new Date().toLocaleTimeString('zh-CN',{hour12:false})}`;
        } catch(e) { $('ops-status').textContent='加载失败：'+e.message; }
      },
      async loadQuality() {
        const status=$('ops-quality-status').value;
        try {
          const data = await api.get('/api/quality/issues', {date:$('ops-end').value, status, limit:50});
          const issues = data.issues || data || [];
          $('ops-quality-list').innerHTML = issues.length
            ? issues.map(issue=>`
              <div class="flex items-start gap-3 p-3 hover:bg-surface-container-low transition-colors">
                <span class="ms text-[16px] text-warning-amber mt-0.5">report_problem</span>
                <div class="flex-1 min-w-0">
                  <div class="text-sm text-on-surface font-medium truncate">${esc(issue.title||issue.description||'质量问题')}</div>
                  <div class="text-xs text-text-muted mt-0.5">${esc(issue.campus||'')} ${esc(issue.date||'')}</div>
                </div>
                ${status==='open'?`<button onclick="window._ops.resolve('${esc(issue.key||issue.id)}')" class="text-xs text-primary hover:underline shrink-0">标记解决</button>`:''}
              </div>`).join('')
            : '<div class="p-4 text-xs text-text-muted text-center py-12">暂无质量问题 ✓</div>';
        } catch(e) {
          $('ops-quality-list').innerHTML=`<div class="p-4 text-xs text-text-muted text-center py-8">加载失败：${esc(e.message)}</div>`;
        }
      },
      async resolve(key) {
        try {
          await fetch(api.url('/api/quality/resolve'), {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({issue_key:key})});
          this.loadQuality();
        } catch(e) { alert('操作失败：'+e.message); }
      },
      async loadFunnel() {
        const start=$('ops-start').value, end=$('ops-end').value;
        try {
          const data = await api.get('/api/funnel', {start,end});
          const steps = data.steps || data.funnel || [];
          if (!steps.length) { $('ops-funnel').innerHTML='<div class="text-xs text-text-muted text-center py-4">暂无漏斗数据</div>'; return; }
          const max = Math.max(...steps.map(s=>s.count||s.value||0));
          $('ops-funnel').innerHTML = steps.map(s=>{
            const v=s.count||s.value||0, pct=max>0?Math.round(v/max*100):0;
            return `<div class="flex items-center gap-3 text-sm">
              <span class="w-24 text-right text-text-muted shrink-0 text-xs">${esc(s.label||s.name)}</span>
              <div class="flex-1 h-6 bg-surface-container rounded overflow-hidden">
                <div class="h-full bg-primary/80 rounded flex items-center px-2 text-[11px] text-on-primary font-medium transition-all" style="width:${pct}%">${pct>15?v:''}</div>
              </div>
              <span class="w-12 tabular-nums text-on-surface text-xs">${v}</span>
            </div>`;
          }).join('');
        } catch { $('ops-funnel').innerHTML='<div class="text-xs text-text-muted text-center py-4">漏斗数据不可用</div>'; }
      }
    };

    function renderStaff(data) {
      const list = data.ranking || data.staff || data || [];
      $('ops-staff-rank').innerHTML = list.length
        ? list.slice(0,8).map((s,i)=>{
            const v=s.revenue||s.new_revenue||0;
            return `<div class="flex items-center gap-2 text-xs">
              <span class="w-5 text-center ${i===0?'text-accent font-bold':'text-text-muted'}">${i===0?'♛':i+1}</span>
              <span class="w-16 truncate text-on-surface-variant">${esc(s.campus||'')}</span>
              <span class="flex-1 font-medium text-on-surface">${esc(s.name||'')}</span>
              <span class="tabular-nums text-primary font-semibold">¥${Math.round(v).toLocaleString()}</span>
            </div>`;
          }).join('')
        : '<div class="text-xs text-text-muted text-center py-8">暂无数据</div>';
    }

    window._ops.load();
  }
};
