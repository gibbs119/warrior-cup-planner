import { put, list } from '@vercel/blob';
const PATH = 'warrior-cup-planner/shared.json';
export default async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  if (!process.env.BLOB_READ_WRITE_TOKEN) return res.status(501).json({ error: 'blob-not-provisioned' });
  try {
    if (req.method === 'GET') {
      const { blobs } = await list({ prefix: PATH, limit: 1 });
      if (!blobs.length) return res.json({ plans: {}, notes: [], bags: {}, updatedAt: null });
      const r = await fetch(blobs[0].url, { cache: 'no-store' });
      return res.json(await r.json());
    }
    if (req.method === 'POST') {
      const body = typeof req.body === 'string' ? JSON.parse(req.body) : req.body;
      if (!body || typeof body !== 'object') return res.status(400).json({ error: 'bad-body' });
      const data = { plans: body.plans || {}, notes: (body.notes || []).slice(-500), bags: body.bags || {}, updatedAt: new Date().toISOString() };
      await put(PATH, JSON.stringify(data), { access: 'public', addRandomSuffix: false, allowOverwrite: true, contentType: 'application/json' });
      return res.json({ ok: true, updatedAt: data.updatedAt });
    }
    return res.status(405).json({ error: 'method' });
  } catch (e) { return res.status(500).json({ error: String(e.message || e) }); }
}
