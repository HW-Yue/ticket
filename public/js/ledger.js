import {
  $,
  accounts,
  api,
  btn,
  esc,
  fields,
  metrics,
  money,
  options,
  signed,
  stamp,
  table,
  toast,
} from './core.js'

export function ledgerPage() {
  $('#content').innerHTML =
    `<div class="heading"><h1>财务流水</h1><span>按实际记账时间统计 · 单位为元</span></div>
 <div id="totals"></div>
 <section class="panel"><form class="filters" id="ledger-form">
 <label>记账日期<input type="date" name="day"></label>
 <label>收支类型<select name="kind">${options(['定金', '尾款', '改签差额', '退款'], '全部类型')}</select></label>
 <label>预订渠道<select name="agency"><option value="">全部渠道</option>${['guest', 'agency', 'agency2'].map((k) => `<option value="${k}">${accounts[k]}</option>`).join('')}</select></label>
 <label>原始订单号<input name="booking" type="number" min="1" placeholder="输入数字"></label>
 <button class="primary">查询</button><button type="reset">重置</button></form>
 <div id="entries"></div><div class="pager"></div></section>`
  const form = $('#ledger-form')
  let revision = 0,
    filters = {}
  async function query(page = 1) {
    const current = ++revision
    try {
      const r = await api('ledger?' + new URLSearchParams({ ...filters, page }))
      if (!form.isConnected || current !== revision) return
      $('#totals').innerHTML = metrics([
        ['流水笔数', r.total],
        ['收入', money(r.income)],
        ['支出', money(r.outflow)],
        ['净收款', money(r.net)],
      ])
      $('#entries').innerHTML = table(
        ['流水号', '记账时间', '原始订单', '航班', '旅客 / 渠道', '类型', '金额'],
        r.items.map(
          (
            x,
          ) => `<tr><td>#${x.id}</td><td>${stamp(x.created)}</td><td>${btn('#' + x.booking, 'orderDetail', x.booking)}</td>
   <td>${x.code}</td><td>${esc(x.passenger)}<small>${accounts[x.agency]}</small></td><td>${x.kind}</td><td class="${x.amount < 0 ? 'minus' : 'plus'}">${signed(x.amount)}</td></tr>`,
        ),
        '没有符合条件的流水',
      )
      const pages = Math.max(1, Math.ceil(r.total / r.size))
      $('.pager').innerHTML =
        `<small>第 ${r.page} / ${pages} 页</small><button id="prev" ${page <= 1 ? 'disabled' : ''}>上一页</button><button id="next" ${page >= pages ? 'disabled' : ''}>下一页</button>`
      $('#prev').onclick = () => query(page - 1)
      $('#next').onclick = () => query(page + 1)
    } catch (err) {
      toast(err.message)
    }
  }
  form.onsubmit = (e) => {
    e.preventDefault()
    filters = Object.fromEntries(Object.entries(fields(form)).filter(([, v]) => v))
    query()
  }
  form.onreset = () => {
    filters = {}
    query()
  }
  return query()
}
