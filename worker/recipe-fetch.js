// Cloudflare Worker: fetches a recipe web page (or its photo) for Morsel.
// Browsers can't read other websites directly, so the app asks this Worker instead.
// Paste this whole file into the Worker editor in the Cloudflare dashboard and Deploy.
// Free plan: 100,000 requests a day; it simply stops answering past that, never charges.

// Only the Morsel app (and local testing) may use this relay.
const ALLOWED = ['https://katana-ha.github.io', 'http://localhost:8765'];

const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1';

export default {
  async fetch(req) {
    const origin = req.headers.get('Origin') || '';
    const cors = { 'Access-Control-Allow-Origin': ALLOWED.includes(origin) ? origin : ALLOWED[0], 'Vary': 'Origin' };
    const fail = (status, text) => new Response(text, { status, headers: { ...cors, 'Content-Type': 'text/plain' } });

    if (req.method === 'OPTIONS') return new Response(null, { headers: { ...cors, 'Access-Control-Allow-Methods': 'GET' } });
    if (req.method !== 'GET') return fail(405, 'GET only');
    if (!ALLOWED.includes(origin)) return fail(403, 'Not allowed');

    let target;
    try { target = new URL(new URL(req.url).searchParams.get('url') || ''); } catch (e) { return fail(400, 'Bad address'); }
    if (!/^https?:$/.test(target.protocol)) return fail(400, 'Bad address');

    let res;
    try {
      res = await fetch(target.href, {
        redirect: 'follow',
        headers: { 'User-Agent': UA, 'Accept': 'text/html,application/xhtml+xml,image/avif,image/webp,image/*;q=0.9,*/*;q=0.8', 'Accept-Language': 'en-NZ,en;q=0.9' },
      });
    } catch (e) { return fail(502, 'Could not reach that site'); }

    const type = res.headers.get('Content-Type') || '';
    if (!/text\/html|xhtml|image\//i.test(type)) return fail(415, 'Not a web page or image');
    if (+(res.headers.get('Content-Length') || 0) > 10e6) return fail(413, 'Too large');

    return new Response(res.body, {
      status: res.status,
      headers: { ...cors, 'Content-Type': type, 'Cache-Control': 'public, max-age=3600' },
    });
  },
};
