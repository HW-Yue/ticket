import { $, api, btn, modal, confirmDelete, money, route, state, table, today } from './core.js'
import { flightFields, fareFields } from './flightForms.js'

export function routePage() {
  $('#content').innerHTML =
    `<div class="heading"><h1>航线排班</h1>${btn('＋ 新建航线', 'newRoute', '', 'primary')}</div>
 <section class="panel"><div class="filters"><input type="search" id="route-key" placeholder="航班号、出发或到达城市">
 <select id="route-status"><option value="">全部状态</option><option value="1">已启用</option><option value="0">已停用</option></select>
 <small>按模板批量发布，已发布的班次可在 <a href="#flights">航班管理</a> 中维护。</small></div>
 <div id="plans"></div></section>`
  $('#route-key').oninput = $('#route-status').onchange = draw
  draw()
}
function draw() {
  const term = $('#route-key').value.trim().toLowerCase()
  const enabled = $('#route-status').value
  const rows = state.plans.filter(
    (p) =>
      (!enabled || Number(enabled) === Number(p.enabled)) &&
      [p.code, p.origin, p.destination].some((x) => x.toLowerCase().includes(term)),
  )
  $('#plans').innerHTML = table(
    ['航班号', '航线', '起飞 / 航程', '票价 / 座位', '已排班', '状态', '操作'],
    rows.map(
      (p) => `<tr>
 <td><b>${p.code}</b></td><td>${route(p)}</td><td>${p.takeoff}<small>${p.duration} 分钟</small></td>
 <td>${money(p.price)}<small>${p.capacity} 座</small></td><td>${p.scheduled} 班</td>
 <td>${p.enabled ? '<em>已启用</em>' : '<small>已停用</small>'}</td>
 <td>${p.enabled ? btn('排班', 'schedule', p.id, 'soft') : ''}${btn('编辑', 'editRoute', p.id)}${btn('删除', 'deleteRoute', p.id, 'danger')}</td></tr>`,
    ),
    '没有符合条件的航线',
  )
}
function form(p = {}) {
  modal(
    p.id ? '编辑航线' : '新建航线',
    flightFields(p) +
      `<div class="pair">
 <label>起飞时刻<input type="time" name="takeoff" value="${p.takeoff || '09:00'}" required></label>
 <label>航程（分钟）<input type="number" name="duration" min="1" max="1440" value="${p.duration || 120}" required></label></div>
 ${fareFields(p)}<label>状态<select name="enabled"><option value="1">已启用</option><option value="0" ${p.id && !p.enabled ? 'selected' : ''}>已停用</option></select></label>
 <small>模板只影响后续排班。停用后无法发布新班次。</small>`,
    '保存',
    (data) => api(p.id ? 'routes/' + p.id : 'routes', data, p.id ? 'PUT' : 'POST'),
  )
}
function schedule(id) {
  const p = state.plans.find((p) => p.id === id)
  const occupied = new Set(
    state.flights
      .filter((f) => f.code === p.code && f.departure.slice(11, 16) === p.takeoff)
      .map((f) => f.departure.slice(0, 10)),
  )
  let offset = 1
  while (Array.from({ length: 7 }, (_, i) => today(offset + i)).some((day) => occupied.has(day))) offset++
  modal(
    '批量排班',
    `<section class="summary"><b>${p.code}　${route(p)}</b><p>${p.takeoff} 起飞 · ${p.duration} 分钟 · ${p.capacity} 座 · ${money(p.price)}</p></section>
 <div class="pair"><label>开始日期<input type="date" name="start" min="${today(1)}" value="${today(offset)}" required></label>
 <label>结束日期<input type="date" name="end" min="${today(1)}" value="${today(offset + 6)}" required></label></div>
 <small>执飞星期</small><div class="week">${[...'一二三四五六日'].map((w, i) => `<label><input type="checkbox" name="weekdays" value="${i + 1}" checked><span>周${w}</span></label>`).join('')}</div>
 <p id="batch-preview"></p><small>一次最多 31 天。若同一航班号在相同时刻已有班次，本批全部取消发布。</small>`,
    '确认发布',
    async ({ start, end }, form) => {
      const weekdays = new FormData(form).getAll('weekdays').map(Number)
      if (!weekdays.length) throw Error('请至少选择一个星期')
      const result = await api('routes/' + id + '/schedule', { start, end, weekdays })
      return '已发布 ' + result.count + ' 个班次'
    },
  )
  function preview() {
    const data = new FormData($('#action'))
    const start = Date.parse(data.get('start')),
      end = Date.parse(data.get('end'))
    const weekdays = data.getAll('weekdays').map(Number)
    let n = 0,
      conflicts = 0
    if (end >= start && end - start < 31 * 86400000) {
      for (let t = start; t <= end; t += 86400000)
        if (weekdays.includes(new Date(t).getUTCDay() || 7)) {
          n++
          if (occupied.has(new Date(t).toISOString().slice(0, 10))) conflicts++
        }
    }
    $('#batch-preview').textContent = conflicts
      ? '其中已有 ' + conflicts + ' 个班次，请调整日期或星期'
      : n
        ? `预计发布 ${n} 个班次，共 ${n * p.capacity} 个座位`
        : '请检查日期区间和执飞星期'
  }
  $('#body').onchange = preview
  preview()
}
export const routeActions = {
  newRoute: () => form(),
  editRoute: async (id) => form(await api('routes/' + id)),
  deleteRoute: (id) =>
    confirmDelete(
      '删除航线模板',
      '删除 ' + state.plans.find((p) => p.id === id).code + ' 模板？已发布班次和订单将保留。',
      'routes/' + id,
    ),
  schedule,
}
