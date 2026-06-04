// ── 日报总览 ──────────────────────────────────────────
pages.summary = {
  async render(area, api) {
    const today = new Date().toISOString().slice(0, 10);
    area.innerHTML = `
<div class="p-6 max-w-[1400px] mx-auto flex flex-col gap-4">

  <!-- 页头 -->
  <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
    <div>
      <h1 class="text-lg font-bold text-primary flex items-center gap-2">
        <span class="ms fill">dashboard</span>日报总览
      </h1>
      <p class="text-xs text-text-muted mt-0.5">按日期与校区聚合 · 异常自动告警</p>
    </div>
    <div class="flex gap-2">
      <button onclick="window._sr.copyMissing()" class="flex items-center gap-1 px-3 py-1.5 rounded border border-border-subtle text-sm text-on-surface hover:bg-surface-container-low transition-colors">
        <span class="ms text-[16px]">content_copy</span>未填名单
      </button>
      <button onclick="window._sr.exportCSV()" class="flex items-center gap-1 px-3 py-1.5 rounded border border-border-subtle text-sm text-on-surface hover:bg-surface-container-low transition-colors">
        <span class="ms text-[16px]">download</span>导出CSV
      </button>
      <button onclick="window._sr.load()" class="flex items-center gap-1 px-3 py-1.5 rounded bg-primary text-on-primary text-sm hover:bg-primary-container transition-colors">
        <span class="ms text-[16px]">refresh</span>刷新
      </button>
    </div>
  </div>

  <!-- 筛选栏 -->
  <div class="bg-surface-container-lowest border border-border-subtle rounded-lg p-4 flex flex-wrap gap-3 items-end">
    <div class="flex gap-1">
      <button data-days="0" onclick="window._sr.setQuick(0)" class="px-3 py-1.5 rounded text-xs border border-border-subtle hover:bg-surface-container-high text-on-surface-variant transition-colors">今天</button>
      <button data-days="7" onclick="window._sr.setQuick(7)" class="px-3 py-1.5 rounded text-xs border border-primary bg-primary text-on-primary transition-colors">近7天</button>
      <button data-days="30" onclick="window._sr.setQuick(30)" class="px-3 py-1.5 rounded text-xs border border-border-subtle hover:bg-surface-container-high text-on-surface-variant transition-colors">近30天</button>
    </div>
    <div class="flex gap-2 items-center">
      <input type="date" id="sr-start" value="${today}" onchange="window._sr.load()" class="border border-border-subtle rounded px-2 py-1.5 text-xs text-on-surface bg-surface-container-lowest focus:outline-none focus:border-primary">
      <span class="text-xs text-text-muted">至</span>
      <input type="date" id="sr-end" value="${today}" onchange="window._sr.load()" class="border border-border-subtle rounded px-2 py-1.5 text-xs text-on-surface bg-surface-container-lowest focus:outline-none focus:border-primary">
    </div>
    <select id="sr-campus" onchange="window._sr.load()" class="border border-border-subtle rounded px-2 py-1.5 text-xs text-on-surface bg-surface-container-lowest focus:outline-none focus:border-primary">
      <option value="">全部校区</option>
      ${['一中','二中','吴忠','阅海','实验二小','湖畔','十二小','中海环宇'].map(c=>`<option>${c}</option>`).join('')}
    </select>
    <input id="sr-search" placeholder="搜姓名/备注…" oninput="window._sr.load()" class="border border-border-subtle rounded px-2 py-1.5 text-xs w-36 text-on-surface bg-surface-container-lowest focus:outline-none focus:border-primary">
    <span id="sr-status" class="text-xs text-text-muted ml-auto">加载中…</span>
  </div>

  <!-- KPI 卡片 -->
  <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3" id="sr-kpis">
    ${['总日报','总营收','消课金额','消课课时','新签营收','校长覆盖'].map((label,i)=>`
    <div class="bg-surface-container-lowest border border-border-subtle rounded-lg p-4">
      <div class="text-xs text-text-muted mb-1">${label}</div>
      <div class="text-xl font-bold text-primary tabular-nums" id="sr-kpi-${i}">—</div>
    </div>`).join('')}
  </div>

  <!-- 三列摘要 -->
  <div class="grid grid-cols-1 md:grid-cols-3 gap-3">
    <!-- 校区排行 -->
    <div class="bg-surface-container-lowest border border-border-subtle rounded-lg overflow-hidden">
      <div class="p-3 border-b border-border-subtle flex items-center justify-between">
        <span class="text-sm font-semibold text-on-surface">校区排行</span>
        <div class="flex gap-1" id="sr-rank-tabs">
          <button data-rank="revenue" onclick="window._sr.setRank('revenue')" class="px-2 py-0.5 rounded text-[11px] bg-primary text-on-primary">营收</button>
          <button data-rank="consume" onclick="window._sr.setRank('consume')" class="px-2 py-0.5 rounded text-[11px] border border-border-subtle text-on-surface-variant hover:bg-surface-container-high">消课</button>
          <button data-rank="newRevenue" onclick="window._sr.setRank('newRevenue')" class="px-2 py-0.5 rounded text-[11px] border border-border-subtle text-on-surface-variant hover:bg-surface-container-high">新签</button>
        </div>
      </div>
      <div class="p-3 flex flex-col gap-1.5 min-h-[160px]" id="sr-ranking">
        <div class="text-xs text-text-muted text-center pt-8">加载中…</div>
      </div>
    </div>
    <!-- 异常告警 -->
    <div class="bg-surface-container-lowest border border-border-subtle rounded-lg overflow-hidden">
      <div class="p-3 border-b border-border-subtle flex items-center justify-between">
        <span class="text-sm font-semibold text-on-surface">异常告警</span>
        <span class="text-[11px] text-text-muted" id="sr-alert-meta">0 条</span>
      </div>
      <div class="p-3 flex flex-col gap-1.5 min-h-[160px] text-xs" id="sr-alerts">
        <div class="text-text-muted text-center pt-8">暂无告警</div>
      </div>
    </div>
    <!-- 未填报 -->
    <div class="bg-surface-container-lowest border border-border-subtle rounded-lg overflow-hidden">
      <div class="p-3 border-b border-border-subtle flex items-center justify-between">
        <span class="text-sm font-semibold text-on-surface">未填报</span>
        <span class="text-[11px] text-error font-semibold" id="sr-missing-count">0 人</span>
      </div>
      <div class="p-3 flex flex-wrap gap-1.5 min-h-[160px]" id="sr-missing-tags">
        <div class="text-xs text-text-muted text-center w-full pt-8">加载中…</div>
      </div>
    </div>
  </div>

  <!-- 日报列表 -->
  <div class="bg-surface-container-lowest border border-border-subtle rounded-lg overflow-hidden">
    <div class="p-3 border-b border-border-subtle flex items-center justify-between">
      <span class="text-sm font-semibold text-on-surface">日报明细</span>
      <div class="flex gap-2">
        <button onclick="window._sr.expandAll(true)" class="text-xs text-primary hover:underline">全展开</button>
        <button onclick="window._sr.expandAll(false)" class="text-xs text-text-muted hover:underline">全收起</button>
      </div>
    </div>
    <div id="sr-list" class="p-2 min-h-[200px]">
      <div class="text-xs text-text-muted text-center py-12">加载中…</div>
    </div>
  </div>
</div>

<!-- 详情抽屉 -->
<div id="sr-mask" onclick="window._sr.closeDetail()" class="fixed inset-0 bg-black/30 z-40 hidden"></div>
<div id="sr-drawer" class="fixed right-0 top-0 h-full w-80 bg-surface-container-lowest shadow-xl z-50 flex flex-col translate-x-full transition-transform duration-200">
  <div class="p-4 border-b border-border-subtle flex items-center justify-between">
    <span class="font-semibold text-sm text-primary" id="sr-drawer-title"></span>
    <button onclick="window._sr.closeDetail()" class="ms text-on-surface-variant hover:text-on-surface">close</button>
  </div>
  <div class="flex-1 overflow-y-auto p-4" id="sr-drawer-content"></div>
</div>`;

    // ── 全部逻辑 ──────────────────────────────────────
    const CAMPUS_LIST = ['一中','二中','吴忠','阅海','实验二小','湖畔','十二小','中海环宇'];
    const CAMPUS_NORM = { '阅海万科': '阅海', '实验二小': '实验二小', '中海': '中海环宇' };
    const fmtMoney = v => v >= 10000 ? `¥${(v/10000).toFixed(1)}w` : `¥${Math.round(v).toLocaleString()}`;
    const fmtNum = v => Math.round(v).toLocaleString();
    const esc = s => String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
    const normCampus = c => CAMPUS_NORM[c] || c || '';
    const $ = id => document.getElementById(id);

    let globalReports = [], filteredReports = [], latestMissing = [], activeRank = 'revenue';
    let campusData = {};

    function getRange() {
      return { start: $('sr-start').value, end: $('sr-end').value,
               campus: $('sr-campus').value, q: $('sr-search').value.trim() };
    }

    function getDateList(start, end) {
      const dates = [], s = new Date(start), e = new Date(end);
      for (let d = new Date(s); d <= e; d.setDate(d.getDate()+1))
        dates.push(d.toISOString().slice(0,10));
      return dates;
    }

    window._sr = {
      setQuick(days) {
        const d = new Date(); d.setDate(d.getDate() - days);
        const e = new Date();
        $('sr-start').value = days === 0 ? today : d.toISOString().slice(0,10);
        $('sr-end').value = today;
        document.querySelectorAll('[data-days]').forEach(b => {
          const active = Number(b.dataset.days) === days;
          b.className = active
            ? 'px-3 py-1.5 rounded text-xs border border-primary bg-primary text-on-primary transition-colors'
            : 'px-3 py-1.5 rounded text-xs border border-border-subtle hover:bg-surface-container-high text-on-surface-variant transition-colors';
        });
        this.load();
      },
      setRank(r) {
        activeRank = r;
        document.querySelectorAll('#sr-rank-tabs button').forEach(b => {
          const active = b.dataset.rank === r;
          b.className = active
            ? 'px-2 py-0.5 rounded text-[11px] bg-primary text-on-primary'
            : 'px-2 py-0.5 rounded text-[11px] border border-border-subtle text-on-surface-variant hover:bg-surface-container-high';
        });
        renderRanking();
      },
      expandAll(open) {
        document.querySelectorAll('#sr-list .sr-section').forEach(s => {
          s.classList.toggle('sr-open', open);
        });
      },
      closeDetail() {
        $('sr-drawer').classList.add('translate-x-full');
        $('sr-mask').classList.add('hidden');
      },
      copyMissing() {
        const txt = latestMissing.length ? `今日未填报：${latestMissing.join('、')}` : '今日关键填报已齐全';
        navigator.clipboard?.writeText(txt);
        $('sr-status').textContent = '名单已复制 ✓';
      },
      exportCSV() {
        const rows = [['日期','校区','姓名','岗位','营收','消课','新签','续费']];
        filteredReports.forEach(r => rows.push([r._date||'',r.campus||'',r.name||'',r.type||'',
          r.revenue||0, r.consume_amt||0, r.new_amt||r.new_sign||0, r.renew_amt||r.renew_revenue||0]));
        const csv = rows.map(r=>r.map(v=>`"${String(v).replace(/"/g,'""')}"`).join(',')).join('\n');
        const a = Object.assign(document.createElement('a'),{
          href: URL.createObjectURL(new Blob(['﻿'+csv],{type:'text/csv;charset=utf-8'})),
          download: `鲸锐日报_${$('sr-start').value}_${$('sr-end').value}.csv`
        });
        a.click(); URL.revokeObjectURL(a.href);
      },
      async load() {
        const { start, end, campus, q } = getRange();
        $('sr-status').textContent = '刷新中…';
        try {
          const dates = getDateList(start, end);
          let all = [];
          await Promise.all(dates.map(async d => {
            const data = await api.get('/api/reports', { date: d });
            (data.reports || []).forEach(r => {
              r.campus = normCampus(r.campus);
              r._date = d;
              r._id = `${d}|${r.campus}|${r.type}|${r.name}|${r.submitted_at||''}`;
              all.push(r);
            });
          }));
          globalReports = all;
          let filtered = [...all];
          if (campus) filtered = filtered.filter(r => r.campus === campus);
          if (q) filtered = filtered.filter(r => String(r.name||'').includes(q));
          filteredReports = filtered;
          renderKPIs(filtered);
          buildCampusData(filtered);
          renderRanking();
          renderAlerts(filtered);
          renderMissing(filtered, start, end);
          renderList(filtered);
          $('sr-status').textContent = `更新于 ${new Date().toLocaleTimeString('zh-CN',{hour12:false})}`;
        } catch(e) {
          $('sr-status').textContent = '加载失败：' + e.message;
        }
      }
    };

    function renderKPIs(reports) {
      let rev=0, con=0, hours=0, newRev=0;
      const principals = new Set();
      reports.forEach(r => {
        if (r.type==='principal') { rev+=Number(r.revenue||0); principals.add(r.campus); }
        if (r.type==='coach') { con+=Number(r.consume_amt||0); hours+=Number(r.consume_hours||0); }
        if (r.type==='coach') newRev+=Number(r.new_sign||0)+Number(r.renew_revenue||0);
        if (r.type==='consult') newRev+=Number(r.new_amt||0)+Number(r.renew_amt||0);
      });
      const vals = [reports.length, fmtMoney(rev), fmtMoney(con), hours.toFixed(1)+'h', fmtMoney(newRev), `${principals.size}/8`];
      vals.forEach((v,i) => { const el=$(`sr-kpi-${i}`); if(el) el.textContent=v; });
    }

    function buildCampusData(reports) {
      campusData = {};
      CAMPUS_LIST.forEach(c => { campusData[c]={revenue:0,consume:0,newRevenue:0}; });
      reports.forEach(r => {
        const c = r.campus; if (!campusData[c]) return;
        if (r.type==='principal') campusData[c].revenue+=Number(r.revenue||0);
        if (r.type==='coach') { campusData[c].consume+=Number(r.consume_amt||0); campusData[c].newRevenue+=Number(r.new_sign||0)+Number(r.renew_revenue||0); }
        if (r.type==='consult') campusData[c].newRevenue+=Number(r.new_amt||0)+Number(r.renew_amt||0);
      });
    }

    function renderRanking() {
      const rows = Object.entries(campusData)
        .map(([c,d]) => ({c, v: d[activeRank]||0}))
        .filter(r=>r.v>0).sort((a,b)=>b.v-a.v).slice(0,8);
      if (!rows.length) { $('sr-ranking').innerHTML='<div class="text-xs text-text-muted text-center pt-8">暂无数据</div>'; return; }
      const max = Math.max(...rows.map(r=>r.v));
      $('sr-ranking').innerHTML = rows.map((r,i)=>`
        <div class="flex items-center gap-2 text-xs">
          <span class="w-4 text-center ${i===0?'text-accent font-bold':'text-text-muted'}">${i===0?'♛':i+1}</span>
          <span class="flex-1 truncate text-on-surface">${esc(r.c)}</span>
          <div class="w-16 h-1.5 rounded-full bg-surface-container-high overflow-hidden">
            <div class="h-full rounded-full bg-primary" style="width:${Math.round(r.v/max*100)}%"></div>
          </div>
          <span class="w-16 text-right tabular-nums text-primary font-semibold">${fmtMoney(r.v)}</span>
        </div>`).join('');
    }

    function renderAlerts(reports) {
      const alerts = [];
      const campusHasPrincipal = new Set(reports.filter(r=>r.type==='principal').map(r=>r.campus));
      CAMPUS_LIST.forEach(c => { if (!campusHasPrincipal.has(c)) alerts.push({type:'warn',msg:`${c} 校长未填报`}); });
      reports.forEach(r => {
        if (r.type==='coach' && !Number(r.consume_amt) && !Number(r.new_sign)) alerts.push({type:'warn',msg:`${r.campus} ${r.name||''} 教练数据全零`});
      });
      $('sr-alert-meta').textContent = `${alerts.length} 条`;
      $('sr-alerts').innerHTML = alerts.length
        ? alerts.slice(0,8).map(a=>`<div class="flex items-start gap-1.5 py-1 border-b border-border-subtle last:border-0">
            <span class="ms text-[14px] text-warning-amber mt-0.5">warning</span>
            <span class="text-on-surface">${esc(a.msg)}</span>
          </div>`).join('')
        : '<div class="text-text-muted text-center pt-8">暂无告警 ✓</div>';
    }

    function renderMissing(reports, start, end) {
      if (start !== end) {
        $('sr-missing-tags').innerHTML = '<div class="text-xs text-text-muted w-full text-center pt-8">多日模式不显示未填报</div>';
        $('sr-missing-count').textContent = '—';
        return;
      }
      const filled = new Set(reports.filter(r=>r.type==='principal').map(r=>r.campus));
      const missing = CAMPUS_LIST.filter(c=>!filled.has(c));
      latestMissing = missing;
      $('sr-missing-count').textContent = `${missing.length} 个校区`;
      $('sr-missing-tags').innerHTML = missing.length
        ? missing.map(c=>`<span class="px-2 py-0.5 rounded-full bg-error-container text-error text-[11px] font-medium">${esc(c)}</span>`).join('')
        : '<div class="text-xs text-success-green text-center w-full pt-8">全部校区已填报 ✓</div>';
    }

    function renderList(reports) {
      if (!reports.length) {
        $('sr-list').innerHTML = '<div class="text-xs text-text-muted text-center py-12">暂无日报数据</div>';
        return;
      }
      const byCampus = {};
      reports.forEach(r => {
        const c = r.campus||'未分配';
        if (!byCampus[c]) byCampus[c] = [];
        byCampus[c].push(r);
      });
      const roleMap = {coach:'教练',consult:'顾问',principal:'校长'};
      const roleColor = {coach:'bg-blue-100 text-blue-700',consult:'bg-purple-100 text-purple-700',principal:'bg-amber-100 text-amber-700'};
      let html = '';
      Object.entries(byCampus).sort(([a],[b])=>a.localeCompare(b,'zh')).forEach(([campus, rows]) => {
        html += `<div class="sr-section sr-open mb-2 border border-border-subtle rounded-lg overflow-hidden">
          <div class="flex items-center justify-between px-3 py-2 bg-surface-container-low cursor-pointer select-none" onclick="this.closest('.sr-section').classList.toggle('sr-open')">
            <span class="text-sm font-semibold text-on-surface">📍 ${esc(campus)}</span>
            <span class="text-xs text-text-muted">${rows.length} 份</span>
          </div>
          <div class="sr-body overflow-x-auto">
          <table class="w-full text-xs">
            <thead><tr class="bg-surface-container-low text-text-muted">
              <th class="px-3 py-2 text-left font-medium">日期</th>
              <th class="px-3 py-2 text-left font-medium">姓名</th>
              <th class="px-3 py-2 text-left font-medium">岗位</th>
              <th class="px-3 py-2 text-left font-medium">摘要</th>
              <th class="px-3 py-2 text-left font-medium">操作</th>
            </tr></thead>
            <tbody class="divide-y divide-border-subtle">
              ${rows.map(r=>{
                const time = String(r.submitted_at||r.timestamp||'').slice(11,16)||'—';
                const summary = r.type==='coach'
                  ? `消课¥${r.consume_amt||0} 新签¥${r.new_sign||0}`
                  : r.type==='consult'
                  ? `新签¥${r.new_amt||0} 续费¥${r.renew_amt||0}`
                  : `营收¥${r.revenue||0}`;
                return `<tr class="hover:bg-surface-container-low transition-colors">
                  <td class="px-3 py-2 tabular-nums text-on-surface-variant">${r._date} ${time}</td>
                  <td class="px-3 py-2 font-medium text-on-surface">${esc(r.name||'—')}</td>
                  <td class="px-3 py-2"><span class="px-1.5 py-0.5 rounded-full text-[10px] font-medium ${roleColor[r.type]||'bg-surface-container text-on-surface-variant'}">${roleMap[r.type]||r.type}</span></td>
                  <td class="px-3 py-2 text-on-surface-variant">${summary}</td>
                  <td class="px-3 py-2"><button onclick="window._sr.showDetail('${r._id.replace(/'/g,"\\'")}')" class="text-primary hover:underline text-[11px]">详情</button></td>
                </tr>`;
              }).join('')}
            </tbody>
          </table></div>
        </div>`;
      });
      $('sr-list').innerHTML = html;
    }

    // 补充 showDetail
    window._sr.showDetail = function(id) {
      const r = globalReports.find(x=>x._id===id);
      if (!r) return;
      const roleMap = {coach:'教练',consult:'课程顾问',principal:'校长'};
      const row = (k,v) => v!=null&&v!==''&&v!==0 ? `<div class="flex justify-between py-1.5 border-b border-border-subtle text-sm last:border-0"><span class="text-text-muted">${esc(k)}</span><span class="font-medium text-on-surface">${esc(v)}</span></div>` : '';
      let html = row('日期',r._date)+row('提交时间',r.submitted_at||r.timestamp)+row('校区',r.campus)+row('姓名',r.name)+row('岗位',roleMap[r.type]||r.type);
      if (r.type==='coach') html+=row('消课¥',r.consume_amt)+row('消课时',r.consume_hours)+row('上课节',r.lessons)+row('新签¥',r.new_sign)+row('续费¥',r.renew_revenue)+row('退款¥',r.refund_amount)+row('备注',r.remark);
      if (r.type==='consult') html+=row('新签¥',r.new_amt)+row('新签人',r.new_num)+row('续费¥',r.renew_amt)+row('跟进',r.follow_num)+row('退款¥',r.refund_amount)+row('备注',r.remark);
      if (r.type==='principal') html+=row('营收¥',r.revenue)+row('消课¥',r.consume)+row('新签¥',r.new_amt)+row('续费¥',r.renew_amt)+row('退款¥',r.refund_amount)+row('退款人',r.refund_count)+row('转校',r.transfer_count)+row('备注',r.remark);
      $('sr-drawer-title').textContent = `${r.name||'?'} · ${r.campus||''} · ${roleMap[r.type]||r.type}`;
      $('sr-drawer-content').innerHTML = html;
      $('sr-drawer').classList.remove('translate-x-full');
      $('sr-mask').classList.remove('hidden');
    };

    // 展开/收起样式
    const style = document.createElement('style');
    style.textContent = `.sr-section .sr-body { display: block; } .sr-section:not(.sr-open) .sr-body { display: none; }`;
    document.head.appendChild(style);

    window._sr.load();
  }
};
