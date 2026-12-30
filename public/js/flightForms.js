import { $, api, states, esc, modal, route, today, stamp, confirmDelete } from './core.js'
export function flightFields(f) {
  const cities = ['上海', '北京', '成都', '深圳', '广州', '杭州', '西安', '重庆']
  return `<label>航班号<input name="code" value="${f.code || ''}" placeholder="例如 XY502" required pattern="[A-Z0-9]{2,12}" maxlength="12"></label>
 <datalist id="cities">${cities.map((c) => `<option value="${c}"></option>`).join('')}</datalist>
 <div class="pair"><label>出发城市<input name="origin" list="cities" maxlength="30" required value="${esc(f.origin || '上海')}"></label>
 <label>到达城市<input name="destination" list="cities" maxlength="30" required value="${esc(f.destination || '北京')}"></label></div>`
}
export function fareFields(f) {
  return `<div class="pair"><label>票价（元）<input name="price" type="number" min="1" max="100000" value="${f.price || 800}" required></label>
 <label>总座位数<input name="capacity" type="number" min="${Math.max(1, (f.held || 0) + (f.sold || 0))}" max="1000" value="${f.capacity || 20}" required></label></div>`
}
export function flightForm(f = {}) {
  const departure = f.departure?.slice(0, 16) || today(1) + 'T09:00'
  modal(
    f.id ? '编辑班次' : '发布航班',
    flightFields(f) +
      `<label>起飞时间<input type="datetime-local" name="departure" min="${today(1)}T00:00" value="${departure}" required></label>
 <label>到达时间<input type="datetime-local" name="arrival" required></label>${fareFields(f)}<small>北京时间，支持跨天到达。</small>`,
    '确认保存',
    (data) => api(f.id ? 'flights/' + f.id : 'flights', data, f.id ? 'PUT' : 'POST'),
  )
  const inputs = $('#action').elements
  inputs.departure.onchange = () => {
    if (inputs.departure.value)
      inputs.arrival.value = new Date(Date.parse(inputs.departure.value + 'Z') + 7200000)
        .toISOString()
        .slice(0, 16)
  }
  if (f.arrival) inputs.arrival.value = f.arrival.slice(0, 16)
  else inputs.departure.onchange()
}
export function adjust(f) {
  modal(
    '调价调座',
    `<p>${f.code} · ${route(f)}　已占 ${f.held + f.sold} 座。原订单票价保持不变。</p>` + fareFields(f),
    '保存',
    (data) => api('flights/' + f.id + '/adjust', data),
  )
}
export async function cancel(f) {
  const rows = (await api('orders')).filter(
    (o) => o.flight === f.id && ['NEW', 'HELD', 'ISSUED'].includes(o.state),
  )
  const affected = Object.fromEntries(rows.map((o) => [o.id, o.state]))
  const preview = rows
    .map(
      (o) =>
        '<li>#' +
        o.id +
        ' · ' +
        esc(o.passenger) +
        ' · ' +
        states[o.state] +
        ' · 已付 ¥' +
        o.paid +
        '</li>',
    )
    .join('')
  modal(
    '取消航班',
    `<p>${f.code}　${route(f)}　${stamp(f.departure)}</p><p>已占用 ${rows.length} 座。取消后未付款订单关闭，已付款旅客可免费换班或退款。</p><ul>${preview}</ul>`,
    '确认取消',
    () => api('flights/' + f.id + '/cancel', { affected }),
  )
}
export function deleteFlight(f) {
  confirmDelete(
    '删除班次',
    `确认删除 ${f.code}　${route(f)}　${stamp(f.departure)} 的班次？`,
    'flights/' + f.id,
  )
}
