import {
  $,
  actor,
  accounts,
  air,
  agency,
  api,
  btn,
  dialog,
  guest,
  icon,
  links,
  logo,
  roles,
  site,
  state,
  tabs,
  toast,
} from './js/core.js'
import { searchPage, flightActions } from './js/flights.js'
import { orderPage, drawOrders, orderActions } from './js/orders.js'
import { peoplePage, peopleActions } from './js/passengers.js'
import { overview, reportPage } from './js/reports.js'
import { routePage, routeActions } from './js/routes.js'
import { newsPage, newsActions } from './js/announcements.js'
import { ledgerPage } from './js/ledger.js'

const pages = {
  flights: searchPage,
  overview,
  orders: orderPage,
  stats: reportPage,
  people: peoplePage,
  routes: routePage,
  announcements: newsPage,
  ledger: ledgerPage,
}
const actions = { ...flightActions, ...peopleActions, ...orderActions, ...routeActions, ...newsActions }
const resources = {
  flights: { flights: 'flights', ...(agency ? { profiles: 'profiles' } : {}) },
  overview: { flights: 'flights', orders: 'orders' },
  people: { profiles: 'profiles', recent: 'passengers' },
  orders: { orders: 'orders' },
  stats: { snapshot: 'reports/daily' },
  routes: { plans: 'routes', flights: 'flights' },
  announcements: { news: 'announcements' },
  ledger: {},
}
let page,
  revision = 0

async function load() {
  const current = ++revision
  const hash = location.hash.slice(1)
  page = Object.hasOwn(tabs, hash) ? hash : Object.keys(tabs)[0]
  if (dialog.open) dialog.close()
  const entries = Object.entries(resources[page])
  const loaded = await Promise.all(entries.map(async ([key, path]) => [key, await api(path)]))
  if (current !== revision) return
  Object.assign(state, Object.fromEntries(loaded))
  const nav = Object.entries(tabs)
    .map(([k, v]) => `<a class="${page === k ? 'active' : ''}" href="#${k}">${icon(k)}${v}</a>`)
    .join('')
  const account = guest ? '林晓' : air ? '航空公司管理员' : accounts[actor] + ' · 旅行社管理员'
  const who = `<span class="who"><b>${account[0]}</b>${account}</span>`
  $('header').innerHTML = guest
    ? `<div class="wrap bar">${logo}<nav>${nav}</nav><aside>${links}${who}</aside></div>`
    : `${logo}<small>${roles[site]}</small><nav>${nav}</nav><aside>${links}</aside>`
  const top = guest
    ? ''
    : `<div class="toolbar"><span>${roles[site]}　 /　${tabs[page]}</span>${btn(icon('refresh') + ' 刷新', 'refresh')}${agency ? btn('切换门店', 'switch') : ''}${who}</div>`
  $('main').innerHTML = top + '<div class="wrap" id="content"></div>'
  await pages[page]()
}

document.onclick = async (e) => {
  const node = e.target.closest('[data-act]')
  if (!node) return
  const cmd = node.dataset.act,
    id = Number(node.dataset.id)
  try {
    if (cmd === 'close') return dialog.close()
    if (cmd === 'refresh') {
      await load()
      return toast('已刷新')
    }
    if (cmd === 'switch') {
      sessionStorage.setItem('agencyAccount', actor === 'agency' ? 'agency2' : 'agency')
      return location.reload()
    }
    if (cmd === 'find') {
      state.term = '#' + id
      state.filter = ''
      location.hash = 'orders'
      return
    }
    if (Object.hasOwn(actions, cmd)) await actions[cmd](id, node)
  } catch (err) {
    toast(err.message)
  }
}

async function syncOrders() {
  if (document.hidden || dialog.open || !['orders', 'overview'].includes(page)) return
  const current = revision
  try {
    const latest = await api('orders')
    if (dialog.open || current !== revision || JSON.stringify(latest) === JSON.stringify(state.orders))
      return
    if (page === 'orders') {
      state.orders = latest
      drawOrders()
    } else if (page === 'overview') await load()
  } catch (e) {
    toast(e.message)
  }
}
const refresh = () => load().catch((err) => toast(err.message))
window.addEventListener('reload-page', refresh)
window.onhashchange = refresh
window.onfocus = syncOrders
setInterval(syncOrders, 5000)
refresh()
