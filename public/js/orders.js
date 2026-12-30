import {
  $,
  accounts,
  actor,
  agency,
  air,
  api,
  btn,
  choose,
  date,
  esc,
  guest,
  icon,
  modal,
  money,
  personas,
  route,
  signed,
  stamp,
  state,
  states,
  tabs,
  today,
  toast,
} from './core.js'

async function orderDetail(id) {
  const o = await api('orders/' + id)
  const events = (o.events || [])
    .map(
      (e) =>
        `<li><b>${esc(e.action)}</b> · #${e.booking}<small>${stamp(e.created)}　${accounts[e.actor]}</small></li>`,
    )
    .join('')
  const payments = (o.payments || [])
    .map(
      (p) =>
        `<div class="payment"><span>${p.kind} · #${p.booking}<small>${stamp(p.created)}</small></span><b class="${p.amount < 0 ? 'minus' : 'plus'}">${signed(p.amount)}</b></div>`,
    )
    .join('')
  modal(
    '订单详情 · #' + o.id,
    `<section class="summary"><b>${o.code}　${route(o)}</b>
 <p>${stamp(o.departure)} 起飞${o.arrival ? '　' + stamp(o.arrival) + ' 到达' : ''}</p>
 ${esc(o.passenger)} · ${states[o.state]} · 票价 ${money(o.amount)}</section>
 ${o.guidance ? '<p>' + esc(o.guidance) + '</p>' : ''}
 ${
   o.readonly
     ? '<p>旅客自助订单，仅供查询。</p>'
     : `<h3>办理记录</h3><ol class="timeline">${events || '<small>暂无记录，升级前的操作未追溯。</small>'}</ol>
 <h3>收支明细</h3>${payments || '<p>暂无收支</p>'}`
 }`,
  )
}

async function process(cmd, o, title) {
  const id = o.id
  let body = ''
  if (cmd === 'cancelOrder') body = `<p>确认取消 ${o.code}　${route(o)} 的预订并释放座位？</p>`

  if (cmd === 'board')
    body = `<p>${esc(o.passenger)} · ${o.code}　${route(o)}</p><p>${stamp(o.departure)} 起飞　票号 ${o.ticket}</p><p>确认模拟登记乘机？登记后不可退改，班次也不可取消。</p>`
  if (cmd === 'print')
    body =
      `<p>云程航空 · 教学模拟凭证</p><p>${esc(o.passenger)}　${o.code}　${route(o)}<br>${stamp(o.departure)}</p><p>取票通知　${o.notice}<br>账单　${o.bill}<br>票价 ¥${o.amount}　待付 ¥${o.amount - o.paid}</p>` +
      (o.ticket
        ? `<p>交款发票　${o.invoice}<br>机票　${o.ticket}</p>`
        : '请于起飞前一天持本人证件、通知及账单取票。')
  if (cmd === 'change') {
    state.flights = await api('flights')
    const targets = state.flights.filter(
      (f) => f.bookable && f.id !== o.flight && f.origin === o.origin && f.destination === o.destination,
    )
    if (!targets.length) return toast('暂无同航线可改签班次')
    body = `<p>当前 ${o.code}　${stamp(o.departure)} · 票价 ${money(o.amount)}</p><label>新航班<select name="target">${targets.map((f) => `<option value="${f.id}">${f.code}　${stamp(f.departure)}　${o.state === 'DISRUPTED' ? '免费换班' : money(f.price)}</option>`).join('')}</select></label><section class="summary" id="quote"></section><small>确认后旧凭证失效，请使用新订单的凭证。</small>`
  }
  if (cmd === 'issue') {
    const known = personas.find((p) => p.passenger === o.passenger && p.number.endsWith(o.last4))
    body =
      `<p>${esc(o.passenger)} · ${o.code}　核验后模拟收尾款 ${money(o.amount - o.paid)}</p>` +
      (known
        ? choose('number', '身份证号（演示）', [
            known.number,
            ...personas.filter((p) => p !== known).map((p) => p.number),
          ])
        : '<label>身份证号<input name="number" required></label>') +
      choose('notice', '取票通知编号', [o.notice, '错误凭证']) +
      choose('bill', '账单编号', [o.bill, '错误账单'])
  }
  if (cmd === 'refund') body = esc(o.passenger) + ' · ' + o.code + '　确认退回 ' + money(o.paid) + '？'
  modal(title + ' · #' + id, body, cmd === 'print' ? '打印' : '确认', async (data) => {
    if (cmd === 'print') return window.print()
    const path =
      'orders/' +
      id +
      '/' +
      (cmd === 'cancelOrder' ? 'cancel' : cmd) +
      (cmd === 'change'
        ? '/' + data.target + '?quote=' + state.flights.find((f) => f.id === Number(data.target)).quote
        : '')
    await api(path, cmd === 'issue' ? data : {})
    state.filter = ''
    if (cmd === 'issue') return '模拟尾款支付成功 · 已出票'
  })
  if (cmd === 'change') {
    const select = $('[name=target]')
    select.onchange = () => {
      const price =
        o.state === 'DISRUPTED' ? o.amount : state.flights.find((f) => f.id === Number(select.value)).price
      const refund = Math.max(0, o.paid - price)
      const due = Math.max(0, price - o.paid)
      $('#quote').textContent =
        '新票 ' +
        money(price) +
        ' · 已付转入 ' +
        money(Math.min(o.paid, price)) +
        ' · ' +
        (refund
          ? '本次退回 ' + money(refund)
          : o.ticket
            ? '本次补付 ' + money(due)
            : '取票时支付 ' + money(due))
    }
    select.onchange()
  }
}
async function deposit(id, node) {
  if (node.disabled) return
  node.disabled = true
  try {
    await api('orders/' + id + '/deposit', {})
    state.filter = ''
    toast('模拟支付成功 · 已生成取票通知和账单')
    window.dispatchEvent(new Event('reload-page'))
  } finally {
    node.disabled = false
  }
}
export const orderActions = { orderDetail, deposit }
for (const cmd of ['cancelOrder', 'issue', 'board', 'change', 'refund', 'print']) {
  orderActions[cmd] = (id, node) =>
    process(
      cmd,
      state.orders.find((o) => o.id === id),
      node.textContent,
    )
}
export function orderPage() {
  const { term, filter } = state
  $('#content').innerHTML =
    `<div class="heading"><h1>${tabs.orders}</h1>${btn(icon('refresh') + ' 刷新订单', 'refresh')}</div>
 <div class="heading"><input id="kw" placeholder="订单号、旅客姓名或航班号" value="${esc(term)}"><select id="status"><option value="">全部状态</option>${Object.entries(
   states,
 )
   .map(([k, v]) => `<option value="${k}">${v}</option>`)
   .join('')}</select></div><div id="orders"></div>`
  if (agency)
    $('#orders').insertAdjacentHTML(
      'beforebegin',
      '<p>' +
        (actor === 'agency'
          ? '上海一部 · 本店代订订单可办理，旅客自助订单仅供查询。'
          : '上海二部 · 仅显示本店代订。自助订单请切换至上海一部。') +
        '</p>',
    )
  const pending = state.orders.filter((o) => !o.readonly && ['DISRUPTED', 'REFUND_DUE'].includes(o.state))
  if (pending.length)
    $('#orders').insertAdjacentHTML(
      'beforebegin',
      '<section class="summary">有 ' +
        pending.length +
        ' 笔订单需处理。航班取消可免费换班或退款，逾期未取票请办理退款。</section>',
    )
  $('#status').value = filter
  $('#status').onchange = $('#kw').oninput = drawOrders
  drawOrders()
}
export function drawOrders() {
  const { orders } = state
  const term = (state.term = $('#kw').value.trim())
  const filter = (state.filter = $('#status').value)
  const rows = orders.filter(
    (o) =>
      (!filter || (filter === 'CHANGED' ? o.history.length : o.state === filter)) &&
      [o, ...o.history].some((r) =>
        /^#\d+$/.test(term)
          ? term === '#' + r.id
          : ('#' + r.id + ' ' + o.passenger + ' ' + r.code).toLowerCase().includes(term.toLowerCase()),
      ),
  )
  $('#orders').innerHTML =
    rows.map(orderHTML).join('') ||
    `<div class="panel empty">${term || filter ? '未找到匹配订单' : guest ? '还没有行程。<a href="#flights">去选航班 →</a>' : '暂无订单'}</div>`
}
function orderHTML(o) {
  const history = o.history
  const source = { guest: '旅客自助 · 上海一部服务', agency: '上海一部代订', agency2: '上海二部代订' }[
    o.agency
  ]
  const due = o.amount - o.paid
  let actions = btn('详情', 'orderDetail', o.id)
  if (!o.readonly) {
    if (o.state === 'NEW')
      actions +=
        btn('取消预订', 'cancelOrder', o.id, 'danger') +
        btn('模拟付定金 ' + money(Math.ceil(o.amount / 5)), 'deposit', o.id)
    if (['HELD', 'ISSUED', 'BOARDED'].includes(o.state)) actions += btn('查看凭证', 'print', o.id)
    if (o.state === 'DISRUPTED' || (['HELD', 'ISSUED'].includes(o.state) && date(o) > today()))
      actions += btn(o.state === 'DISRUPTED' ? '免费换班' : '改签', 'change', o.id)
    if (['DISRUPTED', 'REFUND_DUE'].includes(o.state)) actions += btn('退款', 'refund', o.id)
    if (air && o.state === 'HELD' && date(o) === today(1)) actions += btn('核验取票', 'issue', o.id)
    if (air && o.state === 'ISSUED' && Date.parse(o.departure + '+08:00') > Date.now())
      actions += btn('登记乘机', 'board', o.id)
  }
  const pickup = new Date(Date.parse(date(o)) - 86400000).toISOString().slice(0, 10)
  const hint =
    {
      HELD: pickup + ' 当天取票 · 柜台支付尾款 ' + money(due),
      NEW: '请在 ' + stamp(o.deadline) + ' 前付定金',
      ISSUED: '已结清 · 请使用当前机票乘机',
      REFUND_DUE: '逾期未取，可退 ' + money(o.paid),
      REFUNDED: '已退回 ' + money(o.settled),
      DISRUPTED: '原凭证已冻结，可免费换班或退款 ' + money(o.paid),
    }[o.state] || ''
  return `<article class="panel trip" data-order="${o.id}">
 <div class="tripmeta">订单 #${o.id}　·　${esc(o.passenger)}　·　${source}${o.readonly ? '（只读）' : ''}<strong>${states[o.state]}</strong></div>
 <div class="row"><div><b>${route(o)}　${o.code}</b><small>${stamp(o.departure)} 起飞</small></div>
 <div>票价 ${money(o.amount)}　${o.state === 'REFUNDED' ? '已全额退款' : '已付 ' + money(o.paid)}<small>${hint}</small></div>${actions}</div>
 ${
   history.length
     ? `<details><summary>改签记录（${history.length}）　${history[0].code} → ${o.code}　·　旧凭证已失效</summary>
 ${history
   .map((h, i) => {
     const next = history[i + 1] || o
     return `<p>原单 #${h.id}　${h.code}　${stamp(h.departure)}　票价 ${money(h.amount)}　→　#${next.id}　${next.code}　${stamp(next.departure)}　票价 ${money(next.amount)}<br>原单已付 ${money(h.credit)}，已转入新单。票价变化 ${next.amount >= h.amount ? '+' : '−'}${money(Math.abs(next.amount - h.amount))}。</p>`
   })
   .join('')}</details>`
     : ''
 }</article>`
}
