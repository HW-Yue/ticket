import { $, air, api, btn, confirmDelete, esc, modal, stamp, state, table, tabs } from './core.js'
const audiences = { all: '全部用户', guest: '旅客', agency: '旅行社' }
export function newsPage() {
  $('#content').innerHTML =
    `<div class="heading"><h1>${tabs.announcements}</h1>${air ? btn('＋ 新建公告', 'newPost', '', 'primary') : btn('刷新公告', 'refresh')}</div>
 <section class="panel"><div class="filters"><input type="search" id="post-key" placeholder="搜索标题或正文">${air ? '<select id="published"><option value="">全部状态</option><option value="1">已发布</option><option value="0">草稿</option></select>' : ''}</div><div id="posts"></div></section>`
  $('#post-key').oninput = draw
  if (air) $('#published').onchange = draw
  draw()
}
function draw() {
  const term = $('#post-key').value.trim().toLowerCase()
  const status = $('#published')?.value
  const rows = state.news.filter(
    (x) =>
      (!status || Number(status) === Number(x.published)) &&
      (x.title + x.body).toLowerCase().includes(term),
  )
  $('#posts').innerHTML = air
    ? table(
        ['标题', '接收对象', '更新时间', '状态', '操作'],
        rows.map(
          (n) => `<tr><td class="text-cell"><b>${esc(n.title)}</b></td><td>${audiences[n.audience]}</td>
 <td>${stamp(n.updated_at)}</td><td>${n.published ? '<em>已发布</em>' : '草稿'}</td>
 <td>${btn('查看', 'viewPost', n.id)}${btn('编辑', 'editPost', n.id)}${btn('删除', 'deletePost', n.id, 'danger')}</td></tr>`,
        ),
        '暂无公告',
      )
    : rows
        .map(
          (n) =>
            `<article class="notice"><small>${stamp(n.updated_at)}</small><h2>${esc(n.title)}</h2><p>${esc(n.body)}</p></article>`,
        )
        .join('') || '<div class="empty">暂无公告</div>'
}
function form(n = {}) {
  modal(
    n.id ? '编辑公告' : '新建公告',
    `<label>标题<input name="title" value="${esc(n.title || '')}" maxlength="80" required></label>
 <div class="pair"><label>接收对象<select name="audience">${Object.entries(audiences)
   .map(([k, v]) => `<option value="${k}" ${k === n.audience ? 'selected' : ''}>${v}</option>`)
   .join('')}</select></label>
 <label>发布状态<select name="published"><option value="0">保存草稿</option><option value="1" ${n.published ? 'selected' : ''}>立即发布</option></select></label></div>
 <label>正文<textarea name="body" rows="6" maxlength="2000" required>${esc(n.body || '')}</textarea></label>`,
    '保存',
    (data) => api(n.id ? 'announcements/' + n.id : 'announcements', data, n.id ? 'PUT' : 'POST'),
  )
}
export const newsActions = {
  newPost: () => form(),
  editPost: async (id) => form(await api('announcements/' + id)),
  viewPost: async (id) => {
    const n = await api('announcements/' + id)
    modal(
      n.title,
      `<article class="notice"><small>${stamp(n.updated_at)} · ${audiences[n.audience]}</small><p>${esc(n.body)}</p></article>`,
    )
  },
  deletePost: (id) =>
    confirmDelete('删除公告', '删除后所有接收方都将无法查看这条公告。', 'announcements/' + id),
}
