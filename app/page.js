import fs from 'fs';
import path from 'path';
import ClientExplorer from '@/components/ClientExplorer';

const ROOT = path.join(process.cwd(), 'iron-labs');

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

export default function Page() {
  const tree = listTree(ROOT);
  let trainSample = { count: 0, sample: [] };
  try {
    const arr = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'train.json'), 'utf8'));
    trainSample = { count: arr.length, sample: arr.slice(0, 5) };
  } catch (_) {}
  let agentPyContent = '';
  try { agentPyContent = fs.readFileSync(path.join(ROOT, 'agent.py'), 'utf8'); } catch (_) {}

  return <ClientExplorer tree={tree} trainSample={trainSample} initialContent={agentPyContent} initialPath="agent.py" />;
}
