// ── 物资管理 ──────────────────────────────────────────
pages.inventory = {
  async render(area, api) {
    area.innerHTML = `
<div class="p-6 max-w-[1400px] mx-auto flex flex-col gap-4">
  <div class="flex items-center justify-between">
    <h1 class="text-lg font-bold text-primary flex items-center gap-2"><span class="ms fill">inventory_2</span>物资管理</h1>
    <span class="text-xs text-text-muted">此模块直接跳转至原生页面</span>
  </div>
  <!-- 物资管理页面结构复杂，嵌入原版 iframe 保证功能完整 -->
  <div class="bg-surface-container-lowest border border-border-subtle rounded-lg overflow-hidden" style="height:calc(100vh - 180px)">
    <iframe src="/inventory_stock.html" class="w-full h-full border-0" title="物资管理"></iframe>
  </div>
</div>`;
  }
};
