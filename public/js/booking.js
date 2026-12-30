import { $, agency, api, choose, esc, modal, money, personas, route, stamp, state } from './core.js'

export function book(f) {
  const key = crypto.randomUUID()
  const options = new Map(personas.map((p, i) => ['demo-' + i, p]))
  if (agency) for (const p of state.profiles) options.set('saved-' + p.id, p)
  if (!options.has(state.profile)) state.profile = 'demo-0'
  const picker = agency
    ? `<label>旅客档案<select id="profile">${[...options].map(([key, p]) => `<option value="${key}">${p.id ? '本店' : '演示'} · ${esc(p.passenger)} · ${esc(p.last4 || p.number.slice(-4))}</option>`).join('')}
 <option value="manual">手动录入新旅客</option></select></label>`
    : ''
  modal(
    agency ? '代客预订' : '确认行程',
    `<section class="summary"><b>${route(f)}　${f.code}</b><p>${stamp(f.departure)} 起飞　·　${f.arrival ? stamp(f.arrival) + ' 到达' : '直飞'}</p>票价 ${money(f.price)}　定金 ${money(Math.ceil(f.price / 5))}</section>
 ${picker}<div class="pair"><label>姓名<input name="passenger" maxlength="40" required></label>${choose('sex', '性别', ['女', '男'])}</div>
 <label>单位<input name="company" maxlength="80"></label><label>身份证号（虚构）<input name="number" maxlength="18" required></label>
 <small>预订后 15 分钟内支付定金，起飞前一天到柜台取票。</small>`,
    '确认预订',
    async (data) => {
      const p = options.get(state.profile)
      const passenger = p?.id ? { profile_id: p.id } : p || data
      const result = await api('orders', { ...passenger, request_id: key, flight: f.id, quote: f.quote })
      state.term = ''
      state.filter = ''
      location.hash = 'orders'
      return '预订成功 · 订单 #' + result.id
    },
  )
  function fill() {
    const p = options.get(state.profile)
    for (const k of ['passenger', 'sex', 'company', 'number']) {
      const input = $('#action').elements[k]
      input.value = p ? (k === 'number' && p.id ? '•••• ' + p.last4 : p[k]) : k === 'sex' ? '女' : ''
      input.disabled = !!p
    }
  }
  if (agency) {
    $('#profile').value = state.profile
    $('#profile').onchange = (e) => {
      state.profile = e.target.value
      fill()
    }
  }
  fill()
}
