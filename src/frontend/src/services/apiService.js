const API_BASE = '/api';

export async function fetchArchitectures(page = 1, limit = 20, search = '') {
  const params = new URLSearchParams({ page, limit });
  if (search) params.append('search', search);
  const res = await fetch(`${API_BASE}/architectures?${params.toString()}`);
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Failed to fetch architecture catalog');
  }
  return res.json();
}

export async function fetchArchitectureById(id) {
  const res = await fetch(`${API_BASE}/architectures/${id}`);
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(errorData.detail || `Failed to fetch architecture ${id}`);
  }
  return res.json();
}

export async function triggerScrape() {
  const res = await fetch(`${API_BASE}/scrape`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
  });
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Failed to trigger background scrape');
  }
  return res.json();
}

export async function fetchRecommendation(requirements) {
  const res = await fetch(`${API_BASE}/recommendations`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(requirements),
  });
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Failed to generate architecture recommendation');
  }
  return res.json();
}

