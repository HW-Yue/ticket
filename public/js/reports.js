import { $, state, btn, route, stamp, states, esc, options, date } from './core.js'
export function overview() {
  const { flights, orders } = state
  const live = flights.filter((f) => f.upcoming)
  const sum = (k) => live.reduce((s, f) => s + f[k], 0)
  const todo = orders.filter(
    (o) =>
      ['NEW', 'HELD', 'DISRUPTED', 'REFUND_DUE'].includes(o.state) ||
      (o.state === 'ISSUED' && Date.parse(o.departure + '+08:00') > Date.now()),
  )
  $('#content').innerHTML =
    `<div class="heading"><h1>运营概览</h1>${btn('＋ 发布航班', 'add', '', 'primary')}</div>
 <div class="metrics">${[
   ['待飞航班', live.length],
   ['可售座位', live.reduce((n, f) => n + (f.bookable ? f.available : 0), 0)],
   ['待取票', orders.filter((o) => o.state === 'HELD').length],
   ['已售座位', sum('sold')],
 ]
   .map(([k, v]) => `<section class="panel">${k}<strong>${v}</strong></section>`)
   .join('')}</div>
 <div class="split"><section class="panel"><div class="heading"><h2>航班预订进度</h2><a href="#flights">管理航班 →</a></div>
 ${live.map((f) => `<p>${f.code}　${route(f)}　${stamp(f.departure)}<b style="float:right">${f.capacity - f.available} / ${f.capacity}</b></p><progress value="${f.capacity - f.available}" max="${f.capacity}"></progress>`).join('') || '暂无待飞航班'}</section>
 <section class="panel"><div class="heading"><h2>柜台待办</h2><a href="#orders">查看全部 →</a></div>${
   todo
     .slice(0, 7)
     .map(
       (o) => `<p>${btn('#' + o.id + '　' + esc(o.passenger) + ' · ' + states[o.state], 'find', o.id)}</p>`,
     )
     .join('') || '<div class="empty">暂无待办订单</div>'
 }</section></div>`
}
const line = (f) => f.origin + ' → ' + f.destination
export function reportPage() {
  const { snapshot } = state
  $('#content').innerHTML =
    '<h1>航线统计</h1><section class="panel"><label>起飞日期<select id="day">' +
    options(snapshot.map(date), '全部日期') +
    '</select></label><label>航线<select id="line">' +
    options(snapshot.map(line), '全部航线') +
    '</select></label><label>航班号<select id="code">' +
    options(
      snapshot.map((f) => f.code),
      '全部航班',
    ) +
    '</select></label><div id="report"></div></section>'
  $('#day').onchange = $('#line').onchange = $('#code').onchange = drawReport
  drawReport()
}
function drawReport() {
  const { snapshot } = state
  const day = $('#day').value
  const rows = snapshot.filter(
    (f) =>
      (!day || f.departure.startsWith(day)) &&
      (!$('#line').value || line(f) === $('#line').value) &&
      (!$('#code').value || f.code === $('#code').value),
  )
  const groups = new Map()
  for (const f of rows) {
    if (f.status === 'CANCELLED') continue
    const name = route(f)
    const g = groups.get(name) || { capacity: 0, held: 0, sold: 0, boarded: 0, used: 0, executed: 0 }
    for (const key of ['capacity', 'held', 'sold', 'boarded']) g[key] += f[key]
    if (f.departed) {
      g.executed += f.capacity
      g.used += f.boarded
    }
    groups.set(name, g)
  }
  const rate = (n, d) => (d ? ((100 * n) / d).toFixed(1) + '%' : '—')
  const head =
    '<table><thead><tr><th>航线 / 班次</th><th>座位</th><th>待出票</th><th>已出票</th><th>登记乘机</th><th>客座率</th></tr></thead><tbody>'
  const row = (name, f, r) =>
    `<tr><td>${name}</td><td>${f.capacity}</td><td>${f.held}</td><td>${f.sold}</td><td>${f.boarded}</td><td>${r}</td></tr>`
  $('#report').innerHTML = rows.length
    ? head +
      [...groups].map(([k, g]) => row('<b>' + k + '</b>', g, rate(g.used, g.executed))).join('') +
      rows
        .map((f) =>
          row(
            f.code + ' · ' + stamp(f.departure) + ' ' + route(f),
            f,
            f.status === 'CANCELLED' ? '已取消' : f.departed ? rate(f.boarded, f.capacity) : '未起飞',
          ),
        )
        .join('') +
      '</tbody></table><small>取消班次不计入汇总。客座率仅按已到计划起飞时间的有效班次计算，未起飞时显示 —。</small>'
    : '<p>没有符合条件的班次。</p>'
}
