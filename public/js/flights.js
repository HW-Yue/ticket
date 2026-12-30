import {
  $,
  air,
  agency,
  guest,
  api,
  btn,
  clock,
  date,
  esc,
  fields,
  icon,
  money,
  options,
  route,
  stamp,
  state,
  table,
  tabs,
} from './core.js'
import { book } from './booking.js'
import { adjust, cancel, deleteFlight, flightForm } from './flightForms.js'
export function searchPage() {
  const { flights } = state
  const usable = air ? flights : flights.filter((f) => f.bookable)
  const title = guest
    ? '<div class="hero"><div class="wrap"><small>YUNCHENG AIRLINES</small><h1>下一站，去哪里？</h1><p>查询直飞航班，预订你的下一段旅程。</p></div></div>'
    : `<div class="heading"><h1>${tabs.flights}</h1>${air ? btn('＋ 发布航班', 'add', '', 'primary') : '<span>选择航班后，填写旅客资料</span>'}</div>`
  $('#content').innerHTML =
    title +
    `<form class="search panel" id="search">
 <label>出发城市<select name="origin">${options(
   usable.map((f) => f.origin),
   '全部城市',
 )}</select></label>
 ${btn('⇄', 'swap')}
 <label>到达城市<select name="destination">${options(
   usable.map((f) => f.destination),
   '全部城市',
 )}</select></label>
 <label>出发日期<select name="day">${options(usable.map(date), '全部日期')}</select></label>
 <label>期望时间<select name="when">${options(usable.map(clock), '不限时间')}</select></label>
 <button class="primary">${icon('search')}查询航班</button><button class="plain" type="reset">重置</button></form>
 <div class="heading"><h2 id="count"></h2><div class="list-tools">
 ${air ? '<input type="search" id="flight-key" placeholder="搜索航班号"><select id="flight-stage"><option value="">全部状态</option><option>可预订</option><option>已满座</option><option>已停售</option><option>已取消</option><option>已起飞</option></select>' : ''}
 <select id="sort"><option value="default">推荐排序</option><option value="price">价格从低到高</option><option value="time">起飞时间最早</option></select></div></div>
 <div id="flights"></div>`
  if (air) $('#flight-key').oninput = $('#flight-stage').onchange = drawFlights
  $('#search').onsubmit = (e) => {
    e.preventDefault()
    drawFlights()
  }
  $('#search').onchange = $('#sort').onchange = drawFlights
  $('#search').onreset = () => {
    $('#sort').selectedIndex = 0
    if (air) {
      $('#flight-key').value = ''
      $('#flight-stage').value = ''
    }
    setTimeout(drawFlights)
  }
  drawFlights()
}
function stage(f) {
  return f.bookable
    ? '可预订'
    : f.status === 'CANCELLED'
      ? '已取消'
      : !f.upcoming
        ? '已起飞'
        : f.available
          ? '已停售'
          : '已满座'
}
function drawFlights() {
  const code = $('#flight-key')?.value.trim().toUpperCase()
  const status = $('#flight-stage')?.value
  const { flights } = state
  const { origin, destination, day, when } = fields($('#search')),
    sort = $('#sort').value
  const minutes = (s) => Number(s.slice(0, 2)) * 60 + Number(s.slice(3))
  const dist = (f) => (when ? Math.abs(minutes(clock(f)) - minutes(when)) : 0)
  const rows = flights.filter(
    (f) =>
      (air || f.bookable) &&
      (!code || f.code.includes(code)) &&
      (!status || stage(f) === status) &&
      (!origin || origin === f.origin) &&
      (!destination || destination === f.destination) &&
      (!day || day === date(f)),
  )
  rows.sort((a, b) =>
    sort === 'time'
      ? a.departure.localeCompare(b.departure)
      : sort === 'price'
        ? a.price - b.price
        : Number(b.bookable) - Number(a.bookable) || dist(a) - dist(b) || a.price - b.price,
  )
  $('#count').textContent = (air ? '全部班次' : '可订航班') + ' · ' + rows.length
  $('#flights').innerHTML = air
    ? flightTable(rows)
    : rows
        .map(
          (
            f,
            i,
          ) => `<article class="panel fare"><div class="carrier"><i>➤</i><div><b>云程航空</b><small>${f.code} · 经济舱</small></div></div>
 <div><b class="time">${clock(f)}</b><small>${date(f)}</small></div>
 <div class="path"><b>${esc(f.origin)}</b><span>${f.arrival ? '直飞 · ' + f.arrival.slice(11, 16) + ' 到达' + (date(f) !== f.arrival.slice(0, 10) ? ' +1' : '') : '直飞'}</span><b>${esc(f.destination)}</b></div>
 <div class="price"><small>${i === 0 && sort === 'default' ? (when ? '时间优选' : '最低价') : ''}</small>${money(f.price)}</div>
 <div>${btn(agency ? '代客预订' : '预订', 'book', f.id, 'primary')}<small>余 ${f.available} 座</small></div></article>`,
        )
        .join('')
  if (!rows.length) $('#flights').innerHTML = '<div class="empty">未找到对应航班，请重置筛选条件。</div>'
}
function flightTable(rows) {
  return (
    '<section class="panel compact">' +
    table(
      ['航班号 / 航线', '起飞 / 到达', '余座 / 总座', '票价', '状态', '操作'],
      rows.map(
        (f) => `<tr><td><b>${f.code}</b><small>${route(f)}</small></td>
 <td>${stamp(f.departure)}<small>${f.arrival ? stamp(f.arrival) : '到达时间未录入'}</small></td>
 <td>${f.available} / ${f.capacity}</td><td>${money(f.price)}</td>
 <td>${f.bookable ? '<em>可预订</em>' : '<small>' + stage(f) + '</small>'}</td>
 <td>${f.editable ? btn('编辑', 'editFlight', f.id) : ''}${f.adjustable ? btn('调价调座', 'adjust', f.id) : ''}${f.cancellable ? btn('取消航班', 'cancel', f.id, 'danger') : f.boarded ? '<small>已有乘机记录</small>' : ''}${f.deletable ? btn('删除', 'deleteFlight', f.id, 'danger') : ''}</td></tr>`,
      ),
    ) +
    '</section>'
  )
}
function swap() {
  const { origin, destination } = $('#search').elements
  const a = origin.value,
    b = destination.value
  for (const [el, v] of [
    [origin, b],
    [destination, a],
  ]) {
    if (![...el.options].some((x) => x.value === v)) el.add(new Option(v, v))
    el.value = v
  }
  drawFlights()
}
const flight = (id) => state.flights.find((f) => f.id === id)
export const flightActions = {
  add: () => flightForm(),
  editFlight: async (id) => flightForm(await api('flights/' + id)),
  adjust: (id) => adjust(flight(id)),
  cancel: (id) => cancel(flight(id)),
  deleteFlight: (id) => deleteFlight(flight(id)),
  book: (id) => book(flight(id)),
  swap,
}
