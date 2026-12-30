import { $, api, btn, choose, confirmDelete, esc, modal, personas, stamp, state, table } from './core.js'

export function peoplePage() {
  $('#content').innerHTML =
    `<div class="heading"><h1>旅客档案</h1>${btn('＋ 新建档案', 'newProfile', '', 'primary')}</div>
 <section class="panel"><div class="filters"><input type="search" id="person-key" placeholder="姓名、单位或证件尾号"><small>本店共 ${state.profiles.length} 份档案 · 仅保存证件摘要及尾号</small></div><div id="profiles"></div></section>
 <section class="panel"><h2>本店历史旅客</h2><p>可直接将经办过的旅客存入档案，无需重新录入证件。</p>
 ${table(
   ['旅客', '性别', '单位', '证件尾号', '最近订单', '操作'],
   state.recent.map(
     (
       p,
     ) => `<tr><td>${esc(p.passenger)}</td><td>${p.sex}</td><td>${esc(p.company || '—')}</td><td>${esc(p.last4)}</td>
 <td>${btn('#' + p.id, 'find', p.id)}</td><td>${btn('存入档案', 'fromOrder', p.id)}</td></tr>`,
   ),
   '还没有代订记录',
 )}</section>
 <section class="panel"><h2>演示旅客</h2><div class="person-list">${personas.map((p, i) => `<div><b>${p.passenger}</b><small>${p.company} · 尾号 ${p.number.slice(-4)}</small>${btn('为其订票', 'demoPerson', i)}</div>`).join('')}</div></section>`
  $('#person-key').oninput = draw
  draw()
}
function draw() {
  const term = $('#person-key').value.trim().toLowerCase()
  const people = state.profiles.filter((p) =>
    [p.passenger, p.company, p.last4].some((v) => v.toLowerCase().includes(term)),
  )
  $('#profiles').innerHTML = table(
    ['旅客', '性别', '单位', '证件尾号', '最近修改', '操作'],
    people.map(
      (p) => `<tr><td><b>${esc(p.passenger)}</b></td><td>${p.sex}</td>
 <td>${esc(p.company || '—')}</td><td>•••• ${esc(p.last4)}</td><td>${stamp(p.updated_at)}</td><td>${btn('为其订票', 'person', p.id, 'soft')}${btn('编辑', 'editProfile', p.id)}${btn('删除', 'deleteProfile', p.id, 'danger')}</td></tr>`,
    ),
    term ? '没有匹配的旅客' : '可新建档案，或从下方历史旅客中导入。',
  )
}
function form(p = {}) {
  modal(
    p.id ? '编辑档案' : '新建档案',
    `<div class="pair"><label>姓名<input name="passenger" value="${esc(p.passenger || '')}" maxlength="40" required></label>${choose('sex', '性别', ['女', '男'], p.sex)}</div>
 <label>单位<input name="company" maxlength="80" value="${esc(p.company || '')}"></label>
 <label>身份证号（虚构）<input name="number" maxlength="18" minlength="18" ${p.id ? 'placeholder="留空保留原证件 · 尾号 ' + esc(p.last4) + '"' : 'required'}></label>
 <small>每家门店同一证件只能保存一份档案。修改后只影响后续预订。</small>`,
    '保存',
    (data) => {
      if (!data.number) delete data.number
      return api(p.id ? 'profiles/' + p.id : 'profiles', data, p.id ? 'PUT' : 'POST')
    },
  )
}
function select(key) {
  state.profile = key
  location.hash = 'flights'
}
export const peopleActions = {
  person: (id) => select('saved-' + id),
  demoPerson: (id) => select('demo-' + id),
  newProfile: () => form(),
  editProfile: async (id) => form(await api('profiles/' + id)),
  deleteProfile: (id) =>
    confirmDelete(
      '删除旅客档案',
      '确认删除 ' + esc(state.profiles.find((p) => p.id === id).passenger) + ' 的档案？历史订单保持不变。',
      'profiles/' + id,
    ),
  fromOrder: (id) =>
    modal('存入档案', '<p>将订单 #' + id + ' 的旅客资料保存到本店？</p>', '存入档案', () =>
      api('profiles/from-order/' + id, {}),
    ),
}
