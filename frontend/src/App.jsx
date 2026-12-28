import React, { useEffect, useMemo, useState } from 'react';
import {
  LayoutDashboard, FileText, Folder, ClipboardCheck, BarChart3,
  Users, Route, Wrench, CheckCircle2, Plus, Download,
  RefreshCw, Search, X, Pencil, MessageSquare, Clock
} from 'lucide-react';
import { api } from './api';

const labels = ['applications', 'documents', 'inspections', 'reviews', 'tasks'];
const pretty = x => String(x || '').replaceAll('_', ' ').replace(/^./, c => c.toUpperCase());

const transitions = {
  Open: ['Submitted', 'In Progress', 'Blocked', 'On Hold'],
  Submitted: ['In Review', 'Rejected', 'Blocked'],
  'In Review': ['Approved', 'Rejected', 'In Progress', 'On Hold'],
  'In Progress': ['Scheduled', 'Completed', 'Blocked', 'On Hold'],
  Scheduled: ['Completed', 'In Progress', 'Blocked'],
  Planned: ['In Transit', 'Blocked'],
  'In Transit': ['Completed', 'Blocked'],
  Available: ['In Service', 'On Hold'],
  'In Service': ['Available', 'Blocked'],
  Active: ['On Leave', 'On Hold'],
  'On Leave': ['Active'],
  'On Hold': ['Open', 'In Progress', 'Available'],
  Blocked: ['Open', 'In Progress', 'Submitted'],
  Recorded: ['Verified'],
  Verified: ['Approved', 'Rejected']
};

const iconMap = {
  Overview: LayoutDashboard,
  applications: FileText,
  documents: Folder,
  inspections: ClipboardCheck,
  reviews: CheckCircle2,
  tasks: ClipboardCheck,
  Reports: BarChart3,
  Activity: Clock
};

export default function App() {
  const [page, setPage] = useState('Overview');
  const [rows, setRows] = useState([]);
  const [dash, setDash] = useState(null);
  const [events, setEvents] = useState([]);
  const [q, setQ] = useState('');
  const [err, setErr] = useState('');
  const [online, setOnline] = useState(false);
  const [show, setShow] = useState(false);
  const [busy, setBusy] = useState(false);

  const [selected, setSelected] = useState(null);
  const [comments, setComments] = useState([]);
  const [timeline, setTimeline] = useState([]);
  const [editing, setEditing] = useState(false);
  const [detailBusy, setDetailBusy] = useState(false);
  const [detailError, setDetailError] = useState('');

  async function load() {
    setBusy(true);
    setErr('');
    try {
      const [d, r, a, h] = await Promise.all([
        api.dashboard(),
        api.records(page === 'Overview' || page === 'Reports' || page === 'Activity'
          ? {}
          : { entity_type: page.toLowerCase().replaceAll(' ', '_') }),
        api.activity(),
        api.health()
      ]);
      setDash(d);
      setRows(r);
      setEvents(a);
      setOnline(h.status === 'ok');
    } catch (e) {
      setErr(e.message);
      setOnline(false);
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => { load(); }, [page]);

  const filtered = useMemo(
    () => rows.filter(x =>
      `${x.name} ${x.code} ${x.owner}`.toLowerCase().includes(q.toLowerCase())
    ),
    [rows, q]
  );

  async function openRecord(row) {
    setSelected(row);
    setEditing(false);
    setDetailBusy(true);
    setDetailError('');
    try {
      const [record, c, t] = await Promise.all([
        api.getRecord(row.id),
        api.comments(row.id),
        api.timeline(row.id)
      ]);
      setSelected(record);
      setComments(Array.isArray(c) ? c : c.items || []);
      setTimeline(Array.isArray(t) ? t : t.items || []);
    } catch (e) {
      setDetailError(e.message);
    } finally {
      setDetailBusy(false);
    }
  }

  function closeRecord() {
    setSelected(null);
    setEditing(false);
    setComments([]);
    setTimeline([]);
    setDetailError('');
  }

  async function add(e) {
    e.preventDefault();
    const f = new FormData(e.target);
    try {
      await api.create({
        entity_type: page === 'Overview' ? 'applications' : page.toLowerCase().replaceAll(' ', '_'),
        code: f.get('code'),
        name: f.get('name'),
        category: f.get('category'),
        owner: f.get('owner'),
        status: f.get('status'),
        priority: f.get('priority'),
        due_date: f.get('due_date') || null,
        description: f.get('description')
      });
      setShow(false);
      await load();
    } catch (x) {
      setErr(x.message);
    }
  }

  async function saveRecord(e) {
    e.preventDefault();
    const f = new FormData(e.target);
    try {
      const updated = await api.update(selected.id, {
        name: f.get('name'),
        category: f.get('category'),
        owner: f.get('owner'),
        priority: f.get('priority'),
        due_date: f.get('due_date') || null,
        description: f.get('description')
      });
      setSelected(updated);
      setEditing(false);
      await load();
      const t = await api.timeline(selected.id);
      setTimeline(Array.isArray(t) ? t : t.items || []);
    } catch (e2) {
      setDetailError(e2.message);
    }
  }

  async function changeStatus(e) {
    const status = e.target.value;
    if (!status || !selected) return;
    try {
      const updated = await api.transition(selected.id, {
        status,
        actor: 'Demo Operator',
        note: 'Status updated from PermitPilot'
      });
      setSelected(updated);
      await load();
      const t = await api.timeline(selected.id);
      setTimeline(Array.isArray(t) ? t : t.items || []);
    } catch (e2) {
      setDetailError(e2.message);
    }
  }

  async function addComment(e) {
    e.preventDefault();
    const f = new FormData(e.target);
    const body = String(f.get('body') || '').trim();
    if (!body) return;
    try {
      await api.addComment(selected.id, { author: 'Demo Operator', body });
      const c = await api.comments(selected.id);
      setComments(Array.isArray(c) ? c : c.items || []);
      e.target.reset();
      const t = await api.timeline(selected.id);
      setTimeline(Array.isArray(t) ? t : t.items || []);
    } catch (e2) {
      setDetailError(e2.message);
    }
  }

  async function archiveRecord(row) {
    if (!window.confirm(`Archive ${row.code}?`)) return;
    try {
      await api.archive(row.id);
      if (selected?.id === row.id) closeRecord();
      await load();
    } catch (e) {
      setErr(e.message);
    }
  }

  async function exportCsv() {
    try {
      const b = await api.export();
      const u = URL.createObjectURL(b);
      const a = document.createElement('a');
      a.href = u;
      a.download = 'permitpilot-report.csv';
      a.click();
      URL.revokeObjectURL(u);
    } catch (e) {
      setErr(e.message);
    }
  }

  const activityList = list => list.map((x, i) => (
    <div className="event" key={x.id || i}>
      <b>{x.details || x.body || x.action || 'Record activity'}</b>
      <small>
        {x.actor || x.author || 'System'} · {
          x.created_at ? new Date(x.created_at).toLocaleString() : ''
        }
      </small>
    </div>
  ));

  return (
    <div className="layout">
      <aside>
        <div className="brand"><span>✦</span><b>PermitPilot</b></div>
        <small>WORKSPACE</small>
        {['Overview', ...labels.map(pretty), 'Reports', 'Activity'].map(x => {
          const I = iconMap[x] || LayoutDashboard;
          return (
            <button key={x} className={page === x ? 'active' : ''}
              onClick={() => { setPage(x); setQ(''); }}>
              <I size={17} />{x}
            </button>
          );
        })}
        <div className="user">
          <i>DK</i>
          <div><b>Demo Operator</b><small>Administrator</small></div>
        </div>
      </aside>

      <main>
        <header>
          <span>Workspace / <b>{page}</b></span>
          <div className={online ? 'online' : 'offline'}>
            <i />{online ? 'API connected' : 'API offline'}
            <button onClick={load}><RefreshCw size={15} /></button>
          </div>
        </header>

        <section className="content">
          <div className="heading">
            <div>
              <small>PERMITPILOT / OPERATIONS</small>
              <h1>{page === 'Overview' ? 'Good morning, Operator' : page}</h1>
              <p>Permit lifecycle management for construction and public events.</p>
            </div>
            <div>
              <button className="secondary" onClick={exportCsv}>
                <Download size={15} /> Export CSV
              </button>{' '}
              <button className="primary" onClick={() => setShow(true)}>
                <Plus size={15} /> New record
              </button>
            </div>
          </div>

          {err && <div className="error">{err}</div>}

          {page === 'Overview' ? (
            <>
              <div className="stats">
                <article><small>Total records</small><b>{dash?.total_records ?? '—'}</b><span>Active workspace items</span></article>
                <article><small>Needs attention</small><b>{dash?.overdue ?? '—'}</b><span>Past due date</span></article>
                <article><small>Entity groups</small><b>{Object.keys(dash?.by_type || {}).length}</b><span>Tracked categories</span></article>
                <article><small>Recent events</small><b>{events.length}</b><span>Audit events</span></article>
              </div>
              <div className="columns">
                <article className="panel">
                  <h2>Workspace distribution</h2>
                  <p>Records by operational area</p>
                  {Object.entries(dash?.by_type || {}).map(([k, v]) => (
                    <div className="dist" key={k}>
                      <span>{pretty(k)}</span><b>{v}</b>
                      <i><em style={{ width: `${v / Math.max(dash.total_records, 1) * 100}%` }} /></i>
                    </div>
                  ))}
                </article>
                <article className="panel">
                  <h2>Attention queue</h2>
                  <p>Items with past due dates</p>
                  {dash?.attention?.length ? dash.attention.map(x => (
                    <div className="attention" key={x.id}>
                      <b>{x.code}</b><span>{x.name}</span><small>{x.due_date}</small>
                    </div>
                  )) : <div className="empty"><CheckCircle2 /> No overdue records</div>}
                </article>
              </div>
              <article className="panel">
                <h2>Recent activity</h2>
                {activityList(events.slice(0, 6))}
              </article>
            </>
          ) : page === 'Reports' ? (
            <article className="panel">
              <h2>Operational reports</h2>
              <p>Download active records with status, ownership and due dates.</p>
              <button className="primary" onClick={exportCsv}><Download size={15} /> Download CSV</button>
            </article>
          ) : page === 'Activity' ? (
            <article className="panel">
              <h2>Activity history</h2>
              {activityList(events)}
            </article>
          ) : (
            <article className="panel">
              <div className="tablehead">
                <div><h2>{page}</h2><p>Click a record to view details and manage it.</p></div>
                <div className="search">
                  <Search size={15} />
                  <input placeholder="Search records..." value={q} onChange={e => setQ(e.target.value)} />
                </div>
              </div>
              <div className="scroll">
                <table>
                  <thead>
                    <tr>
                      <th>REFERENCE</th><th>NAME</th><th>OWNER</th>
                      <th>STATUS</th><th>PRIORITY</th><th>DUE DATE</th><th>ACTIONS</th>
                    </tr>
                  </thead>
                  <tbody>
                    {busy ? (
                      <tr><td colSpan="7">Loading...</td></tr>
                    ) : filtered.map(x => (
                      <tr key={x.id} className="record-row" onClick={() => openRecord(x)}>
                        <td><b className="code">{x.code}</b></td>
                        <td><b>{x.name}</b><small>{x.category}</small></td>
                        <td>{x.owner}</td>
                        <td><span className="status">{x.status}</span></td>
                        <td>{x.priority}</td>
                        <td>{x.due_date || '—'}</td>
                        <td>
                          <button className="plain" onClick={e => {
                            e.stopPropagation();
                            archiveRecord(x);
                          }}>Archive</button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                {!filtered.length && !busy && <div className="empty">No matching records.</div>}
              </div>
            </article>
          )}

          <footer>PermitPilot · Demo workspace <span>Built for reliable operations</span></footer>
        </section>
      </main>

      {show && (
        <div className="backdrop" onMouseDown={e => {
          if (e.target === e.currentTarget) setShow(false);
        }}>
          <form className="modal" onSubmit={add}>
            <h2>Create record</h2>
            <label>Reference code<input name="code" required placeholder="REF-100" /></label>
            <label>Name<input name="name" required placeholder="Record name" /></label>
            <div className="grid">
              <label>Category<input name="category" defaultValue="General" /></label>
              <label>Owner<input name="owner" defaultValue="Demo Operator" /></label>
            </div>
            <div className="grid">
              <label>Status<select name="status"><option>Open</option><option>Submitted</option><option>In Progress</option><option>Planned</option><option>Available</option></select></label>
              <label>Priority<select name="priority"><option>Normal</option><option>High</option><option>Critical</option><option>Low</option></select></label>
            </div>
            <label>Due date<input type="date" name="due_date" /></label>
            <label>Description<textarea name="description" /></label>
            <div className="actions">
              <button type="button" className="secondary" onClick={() => setShow(false)}>Cancel</button>
              <button className="primary">Save record</button>
            </div>
          </form>
        </div>
      )}

      {selected && (
        <div className="backdrop detail-backdrop" onMouseDown={e => {
          if (e.target === e.currentTarget) closeRecord();
        }}>
          <section className="modal detail-modal">
            <div className="detail-heading">
              <div>
                <small className="code">{selected.code}</small>
                <h2>{selected.name}</h2>
                <span className="status">{selected.status}</span>
              </div>
              <button className="plain" onClick={closeRecord}><X size={20} /></button>
            </div>

            {detailError && <div className="error">{detailError}</div>}
            {detailBusy ? <div className="empty">Loading record details...</div> : (
              <>
                <div className="detail-actions">
                  <button className="secondary" onClick={() => setEditing(!editing)}>
                    <Pencil size={14} /> {editing ? 'Cancel editing' : 'Edit record'}
                  </button>
                  <button className="secondary" onClick={() => archiveRecord(selected)}>Archive</button>
                </div>

                {editing ? (
                  <form onSubmit={saveRecord}>
                    <label>Name<input name="name" required defaultValue={selected.name} /></label>
                    <div className="grid">
                      <label>Category<input name="category" defaultValue={selected.category} /></label>
                      <label>Owner<input name="owner" defaultValue={selected.owner} /></label>
                    </div>
                    <div className="grid">
                      <label>Priority
                        <select name="priority" defaultValue={selected.priority}>
                          {['Low', 'Normal', 'High', 'Critical'].map(x => <option key={x}>{x}</option>)}
                        </select>
                      </label>
                      <label>Due date<input type="date" name="due_date" defaultValue={selected.due_date || ''} /></label>
                    </div>
                    <label>Description<textarea name="description" defaultValue={selected.description || ''} /></label>
                    <div className="actions">
                      <button type="button" className="secondary" onClick={() => setEditing(false)}>Cancel</button>
                      <button className="primary">Save changes</button>
                    </div>
                  </form>
                ) : (
                  <>
                    <div className="detail-grid">
                      <div><small>OWNER</small><b>{selected.owner || 'Unassigned'}</b></div>
                      <div><small>CATEGORY</small><b>{selected.category || 'General'}</b></div>
                      <div><small>PRIORITY</small><b>{selected.priority}</b></div>
                      <div><small>DUE DATE</small><b>{selected.due_date || 'Not set'}</b></div>
                      <div><small>ENTITY TYPE</small><b>{pretty(selected.entity_type)}</b></div>
                      <div><small>VERSION</small><b>{selected.version}</b></div>
                    </div>
                    <div className="detail-description">
                      <small>DESCRIPTION</small>
                      <p>{selected.description || 'No description provided.'}</p>
                    </div>
                  </>
                )}

                <div className="detail-section">
                  <h3>Workflow status</h3>
                  <label>Move to next status
                    <select value="" onChange={changeStatus}>
                      <option value="">Select an allowed transition</option>
                      {(transitions[selected.status] || []).map(s => <option key={s} value={s}>{s}</option>)}
                    </select>
                  </label>
                  {!(transitions[selected.status] || []).length &&
                    <small>No further transitions are defined for this status.</small>}
                </div>

                <div className="detail-section">
                  <h3><MessageSquare size={15} /> Comments ({comments.length})</h3>
                  <form onSubmit={addComment}>
                    <textarea name="body" required placeholder="Write a comment..." />
                    <div className="actions"><button className="primary">Add comment</button></div>
                  </form>
                  {comments.length ? activityList(comments) : <div className="empty">No comments yet.</div>}
                </div>

                <div className="detail-section">
                  <h3><Clock size={15} /> Record timeline</h3>
                  {timeline.length ? activityList(timeline) : <div className="empty">No timeline events available.</div>}
                </div>
              </>
            )}
          </section>
        </div>
      )}
    </div>
  );
}
