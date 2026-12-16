import { useEffect, useState } from 'react'
import { api } from './api.js'

const STATUS = { pending: 'На согласовании', returned: 'Возвращена', approved: 'Согласована', in_progress: 'В работе', done: 'Выполнена' }

export default function App() {
  const [token, setToken] = useState(localStorage.getItem('token'))
  const [me, setMe] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    if (token) api('/auth/me/', { token }).then(setMe).catch(() => logout())
  }, [token])

  function logout() { localStorage.removeItem('token'); setToken(null); setMe(null) }

  if (!token) return <Login onLogin={(t) => { localStorage.setItem('token', t); setToken(t) }} />
  if (!me) return <p>Загрузка…</p>
  return (
    <div style={{ fontFamily: 'sans-serif', maxWidth: 1000, margin: '20px auto' }}>
      <header style={{ display: 'flex', justifyContent: 'space-between' }}>
        <h2>Полевые работы</h2>
        <div>{me.username} ({me.role}) <button onClick={logout}>Выйти</button></div>
      </header>
      {error && <pre style={{ color: 'crimson' }}>{error}</pre>}
      <Orders token={token} me={me} setError={setError} />
    </div>
  )
}

function Login({ onLogin }) {
  const [username, setU] = useState('')
  const [password, setP] = useState('')
  const [err, setErr] = useState('')
  async function submit(e) {
    e.preventDefault()
    try { const r = await api('/auth/token/', { method: 'POST', body: { username, password } }); onLogin(r.token) }
    catch { setErr('Неверный логин или пароль') }
  }
  return (
    <form onSubmit={submit} style={{ fontFamily: 'sans-serif', maxWidth: 300, margin: '80px auto', display: 'grid', gap: 8 }}>
      <h2>Вход</h2>
      <input placeholder="Логин" value={username} onChange={(e) => setU(e.target.value)} />
      <input placeholder="Пароль" type="password" value={password} onChange={(e) => setP(e.target.value)} />
      <button>Войти</button>
      <span style={{ color: 'crimson' }}>{err}</span>
    </form>
  )
}

function Orders({ token, me, setError }) {
  const [orders, setOrders] = useState([])
  const [status, setStatus] = useState('')
  const [search, setSearch] = useState('')
  const [dict, setDict] = useState({ fields: [], machines: [], types: [], materials: [], users: [] })

  const load = () => api(`/orders/?ordering=-created_at${status ? `&status=${status}` : ''}${search ? `&search=${search}` : ''}`, { token })
    .then((d) => setOrders(d.results)).catch((e) => setError(e.message))

  useEffect(() => { load() }, [status, search])
  useEffect(() => {
    Promise.all(['fields', 'machines', 'work-types', 'materials'].map((p) => api(`/${p}/`, { token }).then((d) => d.results)))
      .then(([fields, machines, types, materials]) => setDict((d) => ({ ...d, fields, machines, types, materials })))
  }, [])

  async function act(id, action, body) {
    setError('')
    try { await api(`/orders/${id}/${action}/`, { method: 'POST', body, token }); load() }
    catch (e) { setError(e.message) }
  }

  const canCreate = me.role === 'agronomist' || me.role === 'admin'
  return (
    <>
      {canCreate && <NewOrder token={token} dict={dict} onCreated={load} setError={setError} />}
      <div style={{ margin: '12px 0' }}>
        <select value={status} onChange={(e) => setStatus(e.target.value)}>
          <option value="">Все статусы</option>
          {Object.entries(STATUS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
        </select>{' '}
        <input placeholder="Поиск" value={search} onChange={(e) => setSearch(e.target.value)} />
      </div>
      <table border="1" cellPadding="6" style={{ borderCollapse: 'collapse', width: '100%' }}>
        <thead><tr><th>№</th><th>Поле</th><th>Работа</th><th>Техника</th><th>Период</th><th>Материалы</th><th>Статус</th><th>Действия</th></tr></thead>
        <tbody>{orders.map((o) => (
          <tr key={o.id}>
            <td>{o.id}</td><td>{o.field_name}</td><td>{o.work_type_name}</td><td>{o.machine_name}</td>
            <td>{new Date(o.start_at).toLocaleString()} – {new Date(o.end_at).toLocaleString()}</td>
            <td>{o.items.map((i) => `${i.material_name}: ${i.quantity}`).join(', ')}</td>
            <td>{STATUS[o.status]}{o.manager_comment && <div><i>{o.manager_comment}</i></div>}</td>
            <td>
              {(me.role === 'manager' || me.role === 'admin') && o.status === 'pending' && <>
                <button onClick={() => act(o.id, 'approve')}>Согласовать</button>{' '}
                <button onClick={() => { const c = prompt('Причина возврата'); if (c) act(o.id, 'reject', { comment: c }) }}>Вернуть</button>
              </>}
              {(me.role === 'operator' || me.role === 'admin') && o.status === 'approved' && <button onClick={() => act(o.id, 'start')}>Начать</button>}
              {(me.role === 'operator' || me.role === 'admin') && o.status === 'in_progress' && <button onClick={() => act(o.id, 'complete')}>Завершить</button>}
            </td>
          </tr>))}</tbody>
      </table>
    </>
  )
}

function NewOrder({ token, dict, onCreated, setError }) {
  const [f, setF] = useState({ field: '', work_type: '', machine: '', executor: '', start_at: '', end_at: '', material: '', quantity: '' })
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value })
  async function submit(e) {
    e.preventDefault(); setError('')
    const body = { field: f.field, work_type: f.work_type, machine: f.machine, executor: f.executor,
      start_at: f.start_at, end_at: f.end_at, items: f.material ? [{ material: f.material, quantity: f.quantity }] : [] }
    try { await api('/orders/', { method: 'POST', body, token }); onCreated() } catch (er) { setError(er.message) }
  }
  const sel = (k, list, label) => (
    <select value={f[k]} onChange={set(k)} required={k !== 'material'}>
      <option value="">{label}</option>{list.map((x) => <option key={x.id} value={x.id}>{x.name}</option>)}
    </select>)
  return (
    <form onSubmit={submit} style={{ display: 'flex', gap: 6, flexWrap: 'wrap', margin: '12px 0' }}>
      {sel('field', dict.fields, 'Поле')}{sel('work_type', dict.types, 'Вид работ')}{sel('machine', dict.machines, 'Техника')}
      <input placeholder="ID механизатора" size={12} value={f.executor} onChange={set('executor')} required />
      <input type="datetime-local" value={f.start_at} onChange={set('start_at')} required />
      <input type="datetime-local" value={f.end_at} onChange={set('end_at')} required />
      {sel('material', dict.materials, 'Материал')}
      <input placeholder="Кол-во" size={8} value={f.quantity} onChange={set('quantity')} />
      <button>Создать заявку</button>
    </form>
  )
}
