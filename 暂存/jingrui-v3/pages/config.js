// ── 系统配置 ──────────────────────────────────────────
pages.config = {
  async render(area, api) {
    area.innerHTML = `
<div class="p-6 max-w-[900px] mx-auto flex flex-col gap-4">
  <div class="flex items-center justify-between">
    <h1 class="text-lg font-bold text-primary flex items-center gap-2"><span class="ms fill">tune</span>系统配置</h1>
    <div class="flex gap-2">
      <button onclick="window._cfg.load()" class="flex items-center gap-1 px-3 py-1.5 rounded border border-border-subtle text-sm text-on-surface hover:bg-surface-container-low transition-colors">
        <span class="ms text-[16px]">refresh</span>刷新
      </button>
      <button onclick="window._cfg.save()" class="flex items-center gap-1 px-3 py-1.5 rounded bg-primary text-on-primary text-sm hover:bg-primary-container transition-colors">
        <span class="ms text-[16px]">save</span>保存
      </button>
    </div>
  </div>
  <div id="cfg-status" class="text-xs text-text-muted"></div>
  <div id="cfg-content" class="flex flex-col gap-4">
    <div class="text-xs text-text-muted text-center py-12">加载中…</div>
  </div>
</div>`;

    const esc = s => String(s??'').replace(/&/g,'&amp;').replace(/</g,'&lt;');
    const $ = id => document.getElementById(id);
    let cfgData = null;

    function renderSection(title, icon, fields) {
      return `<div class="bg-surface-container-lowest border border-border-subtle rounded-lg overflow-hidden">
        <div class="px-4 py-3 border-b border-border-subtle bg-surface-container-low flex items-center gap-2">
          <span class="ms text-[18px] text-on-surface-variant">${icon}</span>
          <span class="text-sm font-semibold text-on-surface">${title}</span>
        </div>
        <div class="p-4 grid grid-cols-1 md:grid-cols-2 gap-4">
          ${fields.map(f=>`
            <div>
              <label class="block text-xs text-text-muted mb-1">${esc(f.label)}</label>
              <input type="${f.type||'text'}" id="cfg-field-${esc(f.key)}" value="${esc(f.value??'')}" class="w-full border border-border-subtle rounded px-3 py-2 text-sm bg-surface-container-lowest focus:outline-none focus:border-primary text-on-surface">
            </div>`).join('')}
        </div>
      </div>`;
    }

    window._cfg = {
      async load() {
        $('cfg-status').textContent='加载中…';
        try {
          const data = await api.get('/api/admin/config');
          cfgData = data;
          const goals = data.goals||{};
          const campusGoals = data.campus_goals||{};
          const CAMPUSES = ['一中','二中','吴忠','阅海','实验二小','湖畔','十二小','中海环宇'];

          $('cfg-content').innerHTML = [
            renderSection('月度目标', 'flag', [
              {key:'total_revenue', label:'总营收目标', value:goals.campusRevenue||goals.total_revenue||''},
              {key:'total_consume', label:'总消课目标', value:goals.campusConsume||goals.total_consume||''},
              {key:'new_cards', label:'新签目标（张）', value:goals.newCards||goals.new_cards||''},
              {key:'new_revenue', label:'新签营收目标', value:goals.newRevenue||goals.new_revenue||''},
              {key:'target_month', label:'目标月份 (YYYY-MM)', value:data.target_month||''},
            ]),
            `<div class="bg-surface-container-lowest border border-border-subtle rounded-lg overflow-hidden">
              <div class="px-4 py-3 border-b border-border-subtle bg-surface-container-low flex items-center gap-2">
                <span class="ms text-[18px] text-on-surface-variant">apartment</span>
                <span class="text-sm font-semibold text-on-surface">校区目标</span>
              </div>
              <div class="overflow-x-auto">
              <table class="w-full text-xs">
                <thead><tr class="bg-surface-container-low text-text-muted border-b border-border-subtle">
                  <th class="px-3 py-2 text-left font-medium">校区</th>
                  <th class="px-3 py-2 text-left font-medium">营收目标</th>
                  <th class="px-3 py-2 text-left font-medium">消课目标</th>
                </tr></thead>
                <tbody class="divide-y divide-border-subtle">
                  ${CAMPUSES.map(c=>{
                    const cg=campusGoals[c]||{};
                    return `<tr>
                      <td class="px-3 py-2 font-medium text-on-surface">${esc(c)}</td>
                      <td class="px-3 py-2"><input type="number" id="cfg-cg-rev-${esc(c)}" value="${cg.revenue||''}" class="w-28 border border-border-subtle rounded px-2 py-1 text-xs bg-surface-container-lowest focus:outline-none focus:border-primary" placeholder="0"></td>
                      <td class="px-3 py-2"><input type="number" id="cfg-cg-con-${esc(c)}" value="${cg.consume||''}" class="w-28 border border-border-subtle rounded px-2 py-1 text-xs bg-surface-container-lowest focus:outline-none focus:border-primary" placeholder="0"></td>
                    </tr>`;
                  }).join('')}
                </tbody>
              </table></div>
            </div>`
          ].join('');
          $('cfg-status').textContent=`已加载 · 目标月份：${data.target_month||'未设置'}`;
        } catch(e) {
          $('cfg-content').innerHTML=`<div class="text-xs text-error text-center py-12">加载失败：${esc(e.message)}</div>`;
          $('cfg-status').textContent='加载失败';
        }
      },
      async save() {
        const CAMPUSES = ['一中','二中','吴忠','阅海','实验二小','湖畔','十二小','中海环宇'];
        const getVal = id => { const el=$(id); return el?el.value:''; };
        const payload = {
          target_month: getVal('cfg-field-target_month'),
          goals: {
            campusRevenue: Number(getVal('cfg-field-total_revenue'))||0,
            campusConsume: Number(getVal('cfg-field-total_consume'))||0,
            newCards: Number(getVal('cfg-field-new_cards'))||0,
            newRevenue: Number(getVal('cfg-field-new_revenue'))||0,
          },
          campus_goals: {}
        };
        CAMPUSES.forEach(c=>{
          payload.campus_goals[c] = {
            revenue: Number(getVal(`cfg-cg-rev-${c}`))||0,
            consume: Number(getVal(`cfg-cg-con-${c}`))||0,
          };
        });
        try {
          const resp = await fetch(api.url('/api/admin/config'), {
            method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)
          });
          if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
          $('cfg-status').textContent='保存成功 ✓ · ' + new Date().toLocaleTimeString('zh-CN',{hour12:false});
        } catch(e) {
          $('cfg-status').textContent='保存失败：'+e.message;
        }
      }
    };

    window._cfg.load();
  }
};
