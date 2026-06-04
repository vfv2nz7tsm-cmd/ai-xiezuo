// ── 小麦数据 ──────────────────────────────────────────
pages.xiaomai = {
  async render(area, api) {
    const today = new Date().toISOString().slice(0,10);
    area.innerHTML = `
<div class="p-6 max-w-[1400px] mx-auto flex flex-col gap-4">
  <div class="flex items-center justify-between">
    <h1 class="text-lg font-bold text-primary flex items-center gap-2"><span class="ms fill">bar_chart</span>小麦数据</h1>
    <div class="flex items-center gap-3">
      <span id="xm-sync-status" class="text-xs text-text-muted"></span>
      <button onclick="window._xm.load()" class="flex items-center gap-1 px-3 py-1.5 rounded bg-primary text-on-primary text-sm hover:bg-primary-container transition-colors">
        <span class="ms text-[16px]">refresh</span>刷新
      </button>
    </div>
  </div>

  <!-- 同步状态 -->
  <div id="xm-status-bar" class="bg-surface-container-lowest border border-border-subtle rounded-lg p-4 grid grid-cols-2 md:grid-cols-4 gap-4">
    ${['总学员','活跃学员','同步时间','同步状态'].map((l,i)=>`
    <div>
      <div class="text-xs text-text-muted mb-1">${l}</div>
      <div class="font-bold text-primary tabular-nums" id="xm-stat-${i}">—</div>
    </div>`).join('')}
  </div>

  <!-- 筛选 -->
  <div class="bg-surface-container-lowest border border-border-subtle rounded-lg p-4 flex flex-wrap gap-3 items-center">
    <select id="xm-campus" onchange="window._xm.loadStudents()" class="border border-border-subtle rounded px-2 py-1.5 text-xs bg-surface-container-lowest focus:outline-none focus:border-primary">
      <option value="">全部校区</option>
      ${['一中','二中','吴忠','阅海','实验二小','湖畔','十二小','中海环宇'].map(c=>`<option>${c}</option>`).join('')}
    </select>
    <select id="xm-student-status" onchange="window._xm.loadStudents()" class="border border-border-subtle rounded px-2 py-1.5 text-xs bg-surface-container-lowest focus:outline-none focus:border-primary">
      <option value="">全部状态</option>
      <option value="active">在读</option>
      <option value="trial">体验</option>
      <option value="inactive">非在读</option>
    </select>
    <input id="xm-q" placeholder="搜索学员…" oninput="window._xm.loadStudents()" class="border border-border-subtle rounded px-2 py-1.5 text-xs w-36 bg-surface-container-lowest focus:outline-none focus:border-primary">
    <span id="xm-count" class="text-xs text-text-muted ml-auto"></span>
  </div>

  <!-- 学员表格 -->
  <div class="bg-surface-container-lowest border border-border-subtle rounded-lg overflow-hidden">
    <div class="overflow-x-auto">
      <table class="w-full text-xs">
        <thead><tr class="bg-surface-container-low text-text-muted border-b border-border-subtle">
          <th class="px-3 py-2 text-left font-medium">姓名</th>
          <th class="px-3 py-2 text-left font-medium">校区</th>
          <th class="px-3 py-2 text-left font-medium">状态</th>
          <th class="px-3 py-2 text-left font-medium">剩余课时</th>
          <th class="px-3 py-2 text-left font-medium">有效期</th>
          <th class="px-3 py-2 text-left font-medium">家长</th>
        </tr></thead>
        <tbody id="xm-student-list" class="divide-y divide-border-subtle">
          <tr><td colspan="6" class="px-3 py-12 text-center text-text-muted">加载中…</td></tr>
        </tbody>
      </table>
    </div>
    <div id="xm-pagination" class="p-3 flex justify-center gap-2"></div>
  </div>
</div>`;

    const esc = s => String(s??'').replace(/&/g,'&amp;').replace(/</g,'&lt;');
    const $ = id => document.getElementById(id);
    let page = 1;
    const statusLabel = {active:'在读',trial:'体验',inactive:'非在读'};
    const statusColor = {active:'bg-green-100 text-green-700',trial:'bg-blue-100 text-blue-700',inactive:'bg-surface-container text-on-surface-variant'};

    window._xm = {
      async load() {
        try {
          const [status, stats] = await Promise.allSettled([
            api.get('/api/xiaomai/status'),
            api.get('/api/xiaomai/students', {limit:0})
          ]);
          if (status.status==='fulfilled') {
            const s = status.value;
            $('xm-stat-2').textContent = s.last_sync ? s.last_sync.slice(0,16) : '未知';
            $('xm-stat-3').textContent = s.status==='ok' ? '正常 ✓' : s.status||'未知';
            $('xm-sync-status').textContent = s.status==='ok' ? '同步正常' : '同步异常';
          }
          if (stats.status==='fulfilled') {
            const d = stats.value;
            $('xm-stat-0').textContent = (d.total||0).toLocaleString();
            $('xm-stat-1').textContent = (d.active||0).toLocaleString();
          }
        } catch {}
        this.loadStudents();
      },
      async loadStudents(p) {
        if (p!=null) page=p;
        const campus=$('xm-campus').value, s=$('xm-student-status').value, q=$('xm-q').value.trim();
        try {
          const data = await api.get('/api/xiaomai/students', {limit:20, page, campus, status:s, q});
          const students = data.students || data.list || [];
          const total = data.total || 0;
          $('xm-count').textContent = `共 ${total} 名学员`;
          $('xm-student-list').innerHTML = students.length
            ? students.map(s=>`<tr class="hover:bg-surface-container-low transition-colors">
                <td class="px-3 py-2 font-medium text-on-surface">${esc(s.name||s.student_name||'—')}</td>
                <td class="px-3 py-2 text-on-surface-variant">${esc(s.campus||'—')}</td>
                <td class="px-3 py-2"><span class="px-1.5 py-0.5 rounded-full text-[10px] font-medium ${statusColor[s.status]||'bg-surface-container text-on-surface-variant'}">${statusLabel[s.status]||s.status||'—'}</span></td>
                <td class="px-3 py-2 tabular-nums text-on-surface">${s.remaining_lessons??s.lesson_remain??'—'}</td>
                <td class="px-3 py-2 text-on-surface-variant">${esc(s.expire_date||s.valid_until||'—')}</td>
                <td class="px-3 py-2 text-on-surface-variant">${esc(s.parent_name||s.guardian||'—')}</td>
              </tr>`).join('')
            : '<tr><td colspan="6" class="px-3 py-12 text-center text-text-muted">暂无数据</td></tr>';

          // 分页
          const totalPages = Math.ceil(total/20);
          $('xm-pagination').innerHTML = totalPages>1
            ? Array.from({length:Math.min(totalPages,10)},(_,i)=>`
                <button onclick="window._xm.loadStudents(${i+1})" class="px-3 py-1 rounded text-xs ${i+1===page?'bg-primary text-on-primary':'border border-border-subtle text-on-surface-variant hover:bg-surface-container-high'} transition-colors">${i+1}</button>
              `).join('')
            : '';
        } catch(e) {
          $('xm-student-list').innerHTML=`<tr><td colspan="6" class="px-3 py-8 text-center text-error text-xs">加载失败：${esc(e.message)}</td></tr>`;
        }
      }
    };

    window._xm.load();
  }
};
