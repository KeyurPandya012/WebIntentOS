import { useState, type FormEvent } from 'react';
import { ArrowRight, Command, ShieldCheck, Layers3 } from 'lucide-react';
import { api, type User } from '../api/client';

export default function Login({onLogin}: {onLogin: (user: User) => void}) {
  const [email, setEmail] = useState(''); const [password, setPassword] = useState('');
  const [busy, setBusy] = useState(false); const [error, setError] = useState('');
  async function submit(event: FormEvent) {
    event.preventDefault(); setBusy(true); setError('');
    try { onLogin(await api<User>('/auth/login', {method: 'POST', body: JSON.stringify({email, password})})); }
    catch (e) {setError(e instanceof Error ? e.message : 'Unable to sign in');} finally {setBusy(false);}
  }
  return <div className="login"><section className="login-story"><a className="brand" href="/"><span className="brand-mark"><Command size={22}/></span>WebIntent<span>OS</span></a>
    <div><span className="eyebrow light">THE OPERATIONS WORKSPACE</span><h1>One workspace.<br/>A clearer way<br/>to work.</h1><p>From user intent to verified action.<br/>Your business, connected and in context.</p><div className="story-feature"><Layers3 size={19}/>Orders, inventory and support. Together.</div><div className="story-feature"><ShieldCheck size={19}/>Access shaped around your role.</div></div><small>WEBINTENTOS / FOUNDATION PREVIEW · 2026</small></section>
    <main className="login-main"><div className="login-box"><span className="eyebrow">WELCOME TO WEBINTENTOS</span><h2>Sign in to your workspace</h2><p className="muted">Use your local demonstration account to continue.</p>
      <form onSubmit={submit}><label htmlFor="email">Work email</label><input id="email" type="email" autoComplete="username" placeholder="you@webintent.example" required value={email} onChange={e=>setEmail(e.target.value)}/>
      <label htmlFor="password">Password</label><input id="password" type="password" autoComplete="current-password" placeholder="Enter your password" required value={password} onChange={e=>setPassword(e.target.value)}/>
      {error && <div className="error" role="alert">{error}</div>}<button className="primary login-submit" disabled={busy}>{busy ? 'Signing in…' : 'Sign in'}<ArrowRight size={17}/></button></form>
      <div className="login-note"><ShieldCheck size={20}/><p><strong>A safe demonstration environment</strong><br/>All business records are synthetic. Set account passwords with the local seed command.</p></div><p className="login-footer">Individual project · SNH-WD-05</p></div></main></div>;
}
