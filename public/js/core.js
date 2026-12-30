export const $ = (s) => document.querySelector(s)
export const esc = (s) =>
  String(s)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
export const stamp = (s) => s.replace('T', ' ').slice(0, 16)
export const fields = (form) => Object.fromEntries(new FormData(form))
export const states = {
  NEW: '待付定金',
  HELD: '待取票',
  ISSUED: '已出票',
  BOARDED: '已乘机',
  EXPIRED: '已过期',
  CLOSED: '已关闭',
  REFUND_DUE: '逾期 · 待退款',
  DISRUPTED: '航班取消 · 请选择退款或换班',
  REFUNDED: '已退款',
  CHANGED: '有改签记录',
}
export const site = document.body.dataset.site,
  guest = site === 'passenger',
  air = site === 'admin',
  agency = site === 'agency'
export const roles = { passenger: '旅客端', agency: '旅行社工作台', admin: '航司管理端' }
export const links = Object.keys(roles)
  .filter((k) => k !== site)
  .map((k) => `<a href="/${k}/">${roles[k]} ↗</a>`)
  .join('')
export const actor = guest ? 'guest' : air ? 'airline' : sessionStorage.getItem('agencyAccount') || 'agency'
export const icons = {
  overview: 'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
  flights: 'M2 12l8-4V4a2 2 0 0 1 4 0v4l8 4v3l-8-2v5l3 2v2l-5-1-5 1v-2l3-2v-5l-8 2z',
  orders: 'M3 5h18v5a2 2 0 0 0 0 4v5H3v-5a2 2 0 0 0 0-4z M15 6v2m0 3v2m0 3v2',
  stats: 'M3 3v18h18M8 16v-4m5 4V5m5 11V9',
  people: 'M4 21a8 7 0 0 1 16 0 M16 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0',
  refresh: 'M20 11a8 8 0 1 0-2 7 M20 4v7h-7',
  search: 'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0M15 15l6 6',
}
export const icon = (k) =>
  `<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="${icons[k]}"/></svg>`
export const logo = '<b class="brand"><i>➤</i>云程航空</b>'
export const route = (f) => esc(f.origin) + ' → ' + esc(f.destination)
export const btn = (label, act, id = '', cls = 'plain') =>
  `<button type="button" class="${cls}" data-act="${act}" data-id="${id}">${label}</button>`
export const options = (values, first) =>
  `<option value="">${first}</option>` +
  [...new Set(values)].map((v) => `<option>${esc(v)}</option>`).join('')
export const money = (n) => '¥' + Number(n).toLocaleString('zh-CN')
export const date = (f) => f.departure.slice(0, 10)
export const clock = (f) => f.departure.slice(11, 16)
export const today = (offset = 0) =>
  new Date(Date.now() + 8 * 3600000 + offset * 86400000).toISOString().slice(0, 10)
export const personas = [
  { passenger: '林晓', sex: '女', company: '示例公司', number: '990000200001010012' },
  { passenger: '陈远', sex: '男', company: '青松设计', number: '990000199805120027' },
  { passenger: '沈晴', sex: '女', company: '海岸科技', number: '990000200303030035' },
]
export function toast(s) {
  const el = $('output')
  el.hidden = false
  el.textContent = s
  clearTimeout(timer)
  timer = setTimeout(() => (el.hidden = true), 3400)
}
Object.assign(icons, {
  routes:
    'M6 7a3 3 0 1 0 0-6 3 3 0 0 0 0 6 M18 23a3 3 0 1 0 0-6 3 3 0 0 0 0 6 M9 4h7a4 4 0 0 1 0 8H8a4 4 0 0 0 0 8h7',
  ledger: 'M4 4h16v17l-4-2-4 2-4-2-4 2z M8 9h8M8 14h5',
  announcements: 'M3 9h6l11-5v16L9 15H3z M6 15l2 6h4l-2-6M9 9v6',
})
export const tabs = guest
  ? { flights: '机票预订', orders: '我的行程', announcements: '航司公告' }
  : air
    ? {
        overview: '运营概览',
        routes: '航线排班',
        flights: '航班管理',
        orders: '柜台取票',
        ledger: '财务流水',
        stats: '航线统计',
        announcements: '公告管理',
      }
    : { orders: '订单管理', flights: '代客预订', people: '旅客档案', announcements: '航司公告' }
export const state = {
  flights: [],
  orders: [],
  profiles: [],
  recent: [],
  plans: [],
  news: [],
  snapshot: [],
  profile: 'demo-0',
  term: '',
  filter: '',
}
export const accounts = {
  guest: '旅客自助',
  agency: '上海一部',
  agency2: '上海二部',
  airline: '航空公司管理员',
  system: '系统',
}
export const signed = (n) => (n > 0 ? '+' : n < 0 ? '−' : '') + money(Math.abs(n))
export const choose = (name, label, values, selected) =>
  `<label>${label}<select name="${name}">${values.map((v) => `<option ${v === selected ? 'selected' : ''}>${esc(v)}</option>`).join('')}</select></label>`
export const table = (heads, rows, empty = '暂无记录') =>
  rows.length
    ? `<div class="table-wrap"><table><thead><tr>${heads.map((h) => `<th>${h}</th>`).join('')}</tr></thead><tbody>${rows.join('')}</tbody></table></div>`
    : `<div class="empty">${empty}</div>`
export const metrics = (pairs) =>
  `<div class="metrics">${pairs.map(([label, value]) => `<section class="panel">${label}<strong>${value}</strong></section>`).join('')}</div>`
export const dialog = $('dialog')
let timer,
  token = sessionStorage.getItem(actor)

let activeLogin
function login() {
  if (!activeLogin)
    activeLogin = authenticate().finally(() => {
      activeLogin = null
    })
  return activeLogin
}

async function authenticate() {
  const result = await api('auth/login', { account: actor, password: 'demo123' })
  token = result.token
  sessionStorage.setItem(actor, token)
}
export async function api(path, data, method = data ? 'POST' : 'GET', retry = true) {
  if (!token && path !== 'auth/login') await login()
  const res = await fetch('/api/v1/' + path, {
    method,
    headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + token },
    body: JSON.stringify(data),
  })
  if (res.status === 401 && path !== 'auth/login' && retry) {
    await login()
    return api(path, data, method, false)
  }
  const result = await res.json()
  if (!res.ok) {
    const message = result.detail
    if (typeof message === 'string') throw Error(message)
    const problem = message?.find((item) => item.type === 'value_error')
    throw Error(problem ? problem.msg.replace('Value error, ', '') : '请检查输入内容和格式')
  }
  return result
}
export function modal(title, body, label, run) {
  $('#action h2').textContent = title
  $('#body').onchange = null
  $('#body').innerHTML = body
  $('#confirm').textContent = label
  $('#confirm').hidden = !run
  $('[role=alert]').textContent = ''
  $('#action').onsubmit = async (e) => {
    e.preventDefault()
    if (!run || $('#confirm').disabled) return
    $('#confirm').disabled = true
    try {
      const result = await run(fields(e.target), e.target)
      if (label === '打印') return
      dialog.close()
      toast(typeof result === 'string' ? result : '办理成功')
      window.dispatchEvent(new Event('reload-page'))
    } catch (err) {
      $('[role=alert]').textContent = err.message
    } finally {
      $('#confirm').disabled = false
    }
  }
  dialog.showModal()
}
export function confirmDelete(title, body, path) {
  modal(title, '<p>' + body + '</p>', '确认删除', () => api(path, undefined, 'DELETE'))
}
