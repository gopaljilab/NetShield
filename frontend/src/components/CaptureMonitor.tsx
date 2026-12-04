import { LineChart, Line, ResponsiveContainer, YAxis, Tooltip, Legend } from 'recharts';
import { useEffect, useState } from 'react';

interface CaptureStatus {
  state: string; interface?: string; error?: string; packets?: number; parsed?: number;
  ignored?: number; bytes?: number; dropped?: number; flows?: number; pending?: number;
  incoming_bytes?: number; outgoing_bytes?: number;
  failed_submissions?: number; submitted?: number;
  dead_letters?: number; queue_overflow?: number; protocols?: Record<string, number>;
}
interface Event {
  id: string; timestamp: number; src_ip: string; src_port: number; dst_ip: string;
  dst_port: number; proto: string; prediction: number; attack_probability: number; model: string;
}
interface Statistics { total: number; normal: number; attacks: number; recent: Event[]; }

export function CaptureMonitor() {
  const [token, setToken] = useState('');
  const [interfaces, setInterfaces] = useState<string[]>([]);
  const [selected, setSelected] = useState('');
  const [status, setStatus] = useState<CaptureStatus>();
  const [stats, setStats] = useState<Statistics>();
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [source, setSource] = useState('live_capture');
  const [rates, setRates] = useState<{pps:number; bps:number; incoming?:number; outgoing?:number}[]>([]);
  const [refresh, setRefresh] = useState(0);

  async function request(path: string, options: RequestInit = {}) {
    const response = await fetch('/api/v1/capture/' + path, { ...options, headers: {
      Authorization: 'Bearer ' + token, 'Content-Type': 'application/json'
    }});
    const data = await response.json();
    if (!response.ok) throw new Error(String(data.detail || response.statusText));
    return data;
  }
  useEffect(() => {
    const controller = new AbortController();
    let previous: {at:number; value:CaptureStatus} | undefined;
    setRates([]);
    let timeout: ReturnType<typeof setTimeout>;
    setStatus(undefined); setStats(undefined); setInterfaces([]); setError('');
    if (!token) return;
    async function poll() {
      try {
        const options = {signal: controller.signal};
        const [list, current, activity] = await Promise.all([
          request('interfaces', options), request('status', options), request('stats?source='+source, options)
        ]);
        if (controller.signal.aborted) return;
        const at = performance.now();
        if (previous && current.state === 'running' && current.packets >= (previous.value.packets ?? Infinity)) {
          const seconds = (at-previous.at)/1000;
          const rate = (value?:number, last?:number) => value === undefined || last === undefined ? undefined : Math.max(0,(value-last)/seconds);
          const sample = {pps:rate(current.packets,previous.value.packets) ?? 0, bps:rate(current.bytes,previous.value.bytes) ?? 0,
            incoming:rate(current.incoming_bytes,previous.value.incoming_bytes), outgoing:rate(current.outgoing_bytes,previous.value.outgoing_bytes)};
          setRates(history => [...history.slice(-59),sample]);
        }
        previous = {at,value:current};
        setInterfaces(list.interfaces); setStatus(current); setStats(activity); setError('');
        setSelected(old => list.interfaces.includes(old) ? old : list.interfaces[0] || '');
      } catch (e) {
        if (!controller.signal.aborted) setError(String(e));
      } finally {
        if (!controller.signal.aborted) timeout = setTimeout(poll, 1000);
      }
    }
    void poll();
    return () => { controller.abort(); clearTimeout(timeout); };
  }, [token, source, refresh]);

  async function command(action: string) {
    setBusy(true);
    try {
      if (action !== 'start') await request('stop', {method:'POST'});
      if (action !== 'stop') await request('start', {method:'POST', body:JSON.stringify({interface:selected})});
      setRefresh(x => x+1);
    } catch(e) { setError(String(e)); }
    finally { setBusy(false); }
  }
  const active = status?.state === 'running' || status?.state === 'starting';
  return <section className="space-y-3 rounded-xl border border-navy-800 bg-navy-900 p-5 text-sm text-slate-200">
    <h2 className="font-bold">Host packet capture</h2>
    <div className="flex flex-wrap items-center gap-3">
      <input className="bg-navy-800 p-2" aria-label="Operator token" placeholder="Operator token" type="password" value={token} onChange={e=>setToken(e.target.value)}/>
      <label className="flex items-center gap-2">Network interface
      <select className="min-w-32 bg-navy-800 p-2" disabled={!interfaces.length} aria-label="Network interface" value={interfaces.length ? selected : ''} onChange={e=>setSelected(e.target.value)}>
        {!interfaces.length && <option value="">{!token ? 'Enter token first' : error ? 'Connection failed' : status ? 'No interfaces available' : 'Loading interfaces…'}</option>}
        {interfaces.map(name=><option key={name}>{name}</option>)}
      </select></label>
      {['start','stop','restart'].map(action=><button className="text-cyan-400 disabled:text-slate-500" key={action}
        disabled={busy || !status || (action==='start' ? active || !selected : !active)}
        onClick={()=>command(action)}>{action === 'start' ? 'Start live capture' : action === 'stop' ? 'Stop capture' : 'Restart capture'}</button>)}
    </div>
    <p role="status">{error || status?.error || status?.state || (token ? 'Connecting…' : 'Enter the host operator token to connect.')}</p>
    {status && <div className="flex flex-wrap gap-4">{Object.entries({
      'Packets':status.packets, 'Parsed':status.parsed, 'Ignored':status.ignored, 'Kernel drops':status.dropped,
      'IP bytes':status.bytes, 'Generated flows':status.flows, 'Queued':status.pending, 'Dead letters':status.dead_letters,
      'Queue drops':status.queue_overflow, 'Failed submissions':status.failed_submissions, 'Acknowledged flows':status.submitted, ...status.protocols
    }).map(([label,value])=><span key={label}>{label} {value ?? '—'}</span>)}</div>}
    {rates.length > 0 && <div><p>{rates[rates.length-1].pps.toFixed(1)} packets/s · {rates[rates.length-1].bps.toFixed(0)} IP bytes/s</p>
      {rates[rates.length-1].incoming !== undefined && <ResponsiveContainer width="100%" height={120}>
        <LineChart data={rates}><YAxis/><Tooltip/><Legend/><Line dataKey="incoming" name="Incoming bytes/s" stroke="#22d3ee" dot={false} isAnimationActive={false}/>
          <Line dataKey="outgoing" name="Outgoing bytes/s" stroke="#a78bfa" dot={false} isAnimationActive={false}/></LineChart>
      </ResponsiveContainer>}</div>}
    <select className="bg-navy-800 p-2" aria-label="Capture prediction source" value={source} onChange={e=>setSource(e.target.value)}>
      <option value="live_capture">Live interface predictions</option><option value="pcap">PCAP replay predictions</option>
    </select>
    {stats && <><p>{stats.total} classified flows · {stats.normal} predicted normal · {stats.attacks} predicted attack</p>
      {!stats.recent.length && <p>No captured flows classified yet.</p>}
      <ul className="max-h-64 overflow-auto">{stats.recent.map(r=><li key={r.id}>
        {new Date(r.timestamp*1000).toLocaleTimeString()} · {r.proto} · {r.src_ip}:{r.src_port} → {r.dst_ip}:{r.dst_port} ·
        {r.prediction ? ' Predicted attack' : ' Predicted normal'} · attack probability {(100*r.attack_probability).toFixed(1)}% · {r.model}
      </li>)}</ul></>}
  </section>;
}
