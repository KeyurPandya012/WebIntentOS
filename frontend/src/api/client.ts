export type User = { id: string; name: string; email: string; role: string; role_label: string; permissions: string[]; csrf_token: string };
export type Row = Record<string, string | number | null>;
export type PageData = { items: Row[]; total: number; page: number; page_size: number };
export type Summary = { scope: string; total_orders: number | null; captured_minor: number | null; failed_payments: number | null; open_tickets: number | null; low_stock: number; monthly: {month: string; amount_minor: number}[]; recent: {code: string; label: string; status: string; date: string}[] };
export const API_BASE = import.meta.env.PROD ? '/api/v1' : (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1');
export class ApiError extends Error { constructor(public status: number, message: string) { super(message); } }
export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, { credentials: 'include', ...init, headers: { 'Content-Type': 'application/json', ...init.headers } });
  if (!response.ok) {
    const body = await response.json().catch(() => ({ message: 'Unable to reach the workspace' }));
    throw new ApiError(response.status, body.message || 'Request failed');
  }
  return response.status === 204 ? undefined as T : response.json();
}
export const money = (minor: number) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', minimumFractionDigits: 0, maximumFractionDigits: 2 }).format(minor / 100);
