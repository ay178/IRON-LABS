import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';

const ROOT = path.join(process.cwd(), 'iron-labs');
const MAX_BYTES = 200 * 1024;

function listTree(dir, prefix = '') {
  const out = [];
  try {
    for (const name of fs.readdirSync(dir).sort()) {
      if (name.startsWith('.git') || name === '__pycache__' || name === 'cache' || name === 'chroma' || name === 'traces') continue;
      const full = path.join(dir, name);
      const rel = path.posix.join(prefix, name);
      const stat = fs.statSync(full);
      if (stat.isDirectory()) {
        out.push({ type: 'dir', path: rel, name });
        out.push(...listTree(full, rel));
      } else {
        out.push({ type: 'file', path: rel, name, size: stat.size });
      }
    }
  } catch (_) {}
  return out;
}

export async function GET(req, { params }) {
  const segs = params?.path || [];
  const route = segs.join('/');

  if (route === '' || route === 'health') {
    return NextResponse.json({ ok: true, message: 'Iron Labs API up' });
  }

  if (route === 'tree') {
    const tree = listTree(ROOT);
    return NextResponse.json({ tree });
  }

  if (route === 'file') {
    const url = new URL(req.url);
    const p = url.searchParams.get('path') || '';
    const full = path.join(ROOT, p);
    if (!full.startsWith(ROOT)) return NextResponse.json({ error: 'invalid path' }, { status: 400 });
    try {
      const stat = fs.statSync(full);
      if (stat.size > MAX_BYTES) {
        return NextResponse.json({ truncated: true, content: fs.readFileSync(full, 'utf8').slice(0, MAX_BYTES) });
      }
      return NextResponse.json({ content: fs.readFileSync(full, 'utf8'), size: stat.size });
    } catch (e) {
      return NextResponse.json({ error: String(e) }, { status: 404 });
    }
  }

  if (route === 'dataset') {
    const url = new URL(req.url);
    const which = url.searchParams.get('which') || 'train';
    const file = which === 'test' ? 'test.json' : 'train.json';
    try {
      const content = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', file), 'utf8'));
      return NextResponse.json({ count: content.length, sample: content.slice(0, 5) });
    } catch (e) {
      return NextResponse.json({ error: String(e) }, { status: 404 });
    }
  }

  return NextResponse.json({ error: 'not found', route }, { status: 404 });
}
