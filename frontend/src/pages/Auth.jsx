import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { authService } from '../services/authService';

export default function Auth({ register = false }) {
  const [message, setMessage] = useState('');
  const [show, setShow] = useState(false);
  const [busy, setBusy] = useState(false);
  const navigate = useNavigate();

  async function submit(e) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    const password = form.get('password');
    if (register && password !== form.get('confirm')) {
      setMessage('Passwords do not match.');
      return;
    }
    const payload = register
      ? {
          full_name: form.get('full_name'),
          phone: form.get('phone'),
          email: form.get('email'),
          password,
        }
      : { email: form.get('email'), password };

    setBusy(true);
    setMessage('');
    try {
      const response = register
        ? await authService.register(payload)
        : await authService.login(payload);
      if (register) {
        setMessage('Account created. Please sign in.');
        navigate('/login', { replace: true });
      } else {
        const { token, user } = response.data.data;
        localStorage.setItem('ev_chargehub_token', token);
        localStorage.setItem('ev_chargehub_user', JSON.stringify(user));
        navigate('/stations', { replace: true });
      }
    } catch (error) {
      setMessage(error.response?.data?.error?.message || 'Could not connect to the server.');
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="auth">
      <aside>
        <h1>Your journey starts here.</h1>
        <p>Plan your charging sessions with EV ChargeHub.</p>
      </aside>
      <form className="card" onSubmit={submit}>
        <h2>{register ? 'Create account' : 'Welcome back'}</h2>
        {register && <>
          <label>Full name<input name="full_name" required minLength={2} maxLength={100} /></label>
          <label>Mobile number<input name="phone" type="tel" pattern="[6-9][0-9]{9}" required /></label>
        </>}
        <label>Email<input name="email" type="email" required /></label>
        <label>Password<input name="password" type={show ? 'text' : 'password'} minLength={register ? 8 : undefined} required /></label>
        {register && <label>Confirm password<input name="confirm" type={show ? 'text' : 'password'} required /></label>}
        <button type="button" className="plain" onClick={() => setShow(!show)}>{show ? 'Hide' : 'Show'} password</button>
        <button className="button" disabled={busy}>{busy ? 'Please wait…' : register ? 'Create account' : 'Sign in'}</button>
        <p role="status">{message}</p>
        <Link to={register ? '/login' : '/register'}>{register ? 'Already registered? Sign in' : 'New here? Create an account'}</Link>
      </form>
    </section>
  );
}
