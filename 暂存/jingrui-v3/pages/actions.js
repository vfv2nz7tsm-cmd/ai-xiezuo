// ── 动作清单 ──────────────────────────────────────────
pages.actions = {
  async render(area, api) {
    const today = new Date().toISOString().slice(0,10);
    area.innerHTML = `
<div class="p-6 max-w-[1400px] mx-auto flex flex-col gap-4">
  <div class="flex items-center justify-between">
    <h1 class="text-lg font-bold text-primary flex items-center gap-2"><span class="ms fill">task_alt</span>动作清单</h1>
    <button onclick="window._act.load()" class="flex items-center gap-1 px-3 py-1.5 rounded bg-primary text-on-primary text-sm hover:bg-primary-container transition-colors">
      <span class="ms text-[16px]">refresh</span>刷新
    </button>
  </div>

  <!-- 日期 -->
  <div class="bg-surface-container-lowest border border-border-subtle rounded-lg p-4 flex flex-wrap gap-3 items-center">
    <div class="flex gap-1">
      <button onclick="window._act.setDay(0)" class="px-3 py-1.5 rounded text-xs border border-primary bg-primary text-on-primary transition-colors" data-act-day="0">今天</button>
      <button onclick="window._act.setDay(1)" class="px-3 py-1.5 rounded text-xs border border-border-subtle hover:bg-surface-container-high text-on-surface-variant transition-colors" data-act-day="1">明天</button>
    </div>
    <input type="date" id="act-date" value="${today}" onchange="window._act.load()" class="border border-border-subtle rounded px-2 py-1.5 text-xs bg-surface-container-lowest focus:outline-none focus:border-primary">
    <select id="act-campus" onchange="window._act.load()" class="border border-border-subtle rounded px-2 py-1.5 text-xs bg-surface-container-lowest focus:outline-none focus:border-primary">
      <option value="">全部校区</option>
      ${['一中','二中','吴忠','阅海','实验二小','湖畔','十二小','中海环宇'].map(c=>`<option>${c}</option>`).join('')}
    </select>
    <span id="act-status" class="text-xs text-text-muted ml-auto">加载中…</span>
  </div>

  <!-- 内容 -->
  <div id="act-content" class="flex flex-col gap-3">
    <div class="text-xs text-text-muted text-center py-12">加载中…</div>
  </div>
</div>`;

    const esc = s => String(s??'').replace(/&/g,'&amp;').replace(/</g,'&lt;');
    const $ = id => document.getElementById(id);
    const typeMap = {coach:'教练',consult:'顾问',principal:'校长'};
    const typeColor = {coach:'bg-blue-100 text-blue-700',consult:'bg-purple-100 text-purple-700',principal:'bg-amber-100 text-amber-700'};

    window._act = {
      setDay(offset) {
        const d = new Date(); d.setDate(d.getDate()+offset);
        $('act-date').value = d.toISOString().slice(0,10);
        document.querySelectorAll('[data-act-day]').forEach(b=>{
          const active = Number(b.dataset.actDay)===offset;
          b.className = active
            ? 'px-3 py-1.5 rounded text-xs border border-primary bg-primary text-on-primary transition-colors'
            : 'px-3 py-1.5 rounded text-xs border border-border-subtle hover:bg-surface-container-high text-on-surface-variant transition-colors';
        });
        this.load();
      },
      async load() {
        const date=$('act-date').value, campus=$('act-campus').value;
        $('act-status').textContent='刷新中…';
        try {
          const data = await api.get('/api/reports', {date});
          let reports = data.reports||[];
          if (campus) reports = reports.filter(r=>r.campus===campus);

          // 提取 actions 字段
          const items = [];
          reports.forEach(r=>{
            const actions = r.tomorrow_actions || r.actions || r.plan || [];
            const arr = Array.isArray(actions) ? actions : (typeof actions==='string'&&actions?[actions]:[]);
            arr.forEach(a=>{
              items.push({campus:r.campus||'',name:r.name||'',type:r.type||'',action:typeof a==='object'?(a.content||a.text||JSON.stringify(a)):a});
            });
            // 也把 action_items 字段处理一下
            const fields = ['action_1','action_2','action_3','focus','tomorrow_focus'];
            fields.forEach(f=>{ if(r[f]) items.push({campus:r.campus||'',name:r.name||'',type:r.type||'',action:r[f]}); });
          });

          if (!items.length) {
            $('act-content').innerHTML='<div class="bg-surface-container-lowest border border-border-subtle rounded-lg p-8 text-xs text-text-muted text-center">该日期暂无动作计划数据</div>';
            $('act-status').textContent=`${reports.length} 份日报，无动作字段`;
            return;
          }

          // 按校区分组
          const byCampus={};
          items.forEach(item=>{
            const c=item.campus||'未分配';
            if(!byCampus[c]) byCampus[c]=[];
            byCampus[c].push(item);
          });

          $('act-content').innerHTML = Object.entries(byCampus).sort(([a],[b])=>a.localeCompare(b,'zh')).map(([c,rows])=>`
            <div class="bg-surface-container-lowest border border-border-subtle rounded-lg overflow-hidden">
              <div class="px-4 py-2.5 border-b border-border-subtle bg-surface-container-low flex items-center gap-2">
                <span class="text-sm font-semibold text-on-surface">📍 ${esc(c)}</span>
                <span class="text-xs text-text-muted">${rows.length} 条</span>
              </div>
              <div class="divide-y divide-border-subtle">
                ${rows.map(item=>`
                  <div class="flex items-start gap-3 px-4 py-3 hover:bg-surface-container-low transition-colors">
                    <span class="ms text-[16px] text-primary/60 mt-0.5 shrink-0">check_circle</span>
                    <div class="flex-1 min-w-0">
                      <div class="text-sm text-on-surface">${esc(item.action)}</div>
                      <div class="flex items-center gap-2 mt-1">
                        <span class="px-1.5 py-0.5 rounded-full text-[10px] font-medium ${typeColor[item.type]||'bg-surface-container text-on-surface-variant'}">${typeMap[item.type]||item.type}</span>
                        <span class="text-xs text-text-muted">${esc(item.name)}</span>
                      </div>
                    </div>
                  </div>`).join('')}
              </div>
            </div>`).join('');
          $('act-status').textContent=`${items.length} 条动作`;
        } catch(e) {
          $('act-content').innerHTML=`<div class="bg-surface-container-lowest border border-border-subtle rounded-lg p-8 text-xs text-error text-center">加载失败：${esc(e.message)}</div>`;
          $('act-status').textContent='加载失败';
        }
      }
    };

    window._act.load();
  }
};
