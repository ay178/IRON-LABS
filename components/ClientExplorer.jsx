'use client';

import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { ScrollArea } from '@/components/ui/scroll-area';
import {
  Download, FileCode, Folder, FolderOpen, Brain, Wrench, Database,
  GitBranch, Sparkles, ChevronRight, Copy, Check, Trophy, Cpu, Search, FileText
} from 'lucide-react';

const FILE_ICONS = { py: FileCode, md: FileText, json: FileText, txt: FileText };

function TreeNode({ node, depth, open, toggle, onSelect, selected }) {
  if (node.type === 'dir') {
    const isOpen = open.has(node.path);
    return (
      <button
        onClick={() => toggle(node.path)}
        className="flex items-center w-full px-2 py-1 hover:bg-slate-800/60 rounded text-left text-sm gap-1"
        style={{ paddingLeft: depth * 14 + 6 }}
      >
        <ChevronRight className={`w-3 h-3 transition-transform ${isOpen ? 'rotate-90' : ''}`} />
        {isOpen ? <FolderOpen className="w-4 h-4 text-amber-500" /> : <Folder className="w-4 h-4 text-amber-500" />}
        <span className="font-medium">{node.name}</span>
      </button>
    );
  }
  const ext = node.name.split('.').pop();
  const Icon = FILE_ICONS[ext] || FileCode;
  const isSel = selected === node.path;
  return (
    <button
      onClick={() => onSelect(node.path)}
      className={`flex items-center w-full px-2 py-1 rounded text-left text-sm gap-1.5 ${isSel ? 'bg-amber-500/15 text-amber-400' : 'hover:bg-slate-800/60'}`}
      style={{ paddingLeft: depth * 14 + 22 }}
    >
      <Icon className="w-3.5 h-3.5 text-blue-400" />
      <span>{node.name}</span>
      <span className="ml-auto text-xs text-slate-500">{node.size}b</span>
    </button>
  );
}

function buildVisible(tree, open) {
  const out = [];
  for (const n of tree) {
    const parts = n.path.split('/');
    parts.pop();
    const visible = parts.every((_, i) => open.has(parts.slice(0, i + 1).join('/')));
    if (visible) {
      const depth = n.path.split('/').length - 1;
      out.push({ ...n, depth });
    }
  }
  return out;
}

export default function ClientExplorer({ tree, trainSample, initialContent, initialPath }) {
  const [open, setOpen] = useState(new Set(['agent', 'agent/agents', 'agent/prompts', 'agent/tools', 'agent/llm', 'data', 'eval', 'scripts', 'docs']));
  const [selected, setSelected] = useState(initialPath);
  const [content, setContent] = useState(initialContent);
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(false);

  const loadFile = async (p) => {
    setSelected(p);
    setLoading(true);
    try {
      const r = await fetch(`/api/file?path=${encodeURIComponent(p)}`);
      const d = await r.json();
      setContent(d.content || `(error: ${d.error || 'unknown'})`);
    } catch (e) {
      setContent(`Error: ${String(e)}`);
    }
    setLoading(false);
  };

  const toggle = (p) => {
    const n = new Set(open);
    n.has(p) ? n.delete(p) : n.add(p);
    setOpen(n);
  };

  const visible = buildVisible(tree, open);
  const copy = () => { navigator.clipboard.writeText(content); setCopied(true); setTimeout(() => setCopied(false), 1500); };

  const fileCount = tree.filter((n) => n.type === 'file').length;
  const pyCount = tree.filter((n) => n.name?.endsWith('.py')).length;
  const totalBytes = tree.reduce((s, n) => s + (n.size || 0), 0);

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 text-slate-100">
      <header className="border-b border-slate-800 backdrop-blur sticky top-0 z-10 bg-slate-950/80">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-amber-400 to-orange-600 flex items-center justify-center shadow-lg shadow-orange-500/30">
              <Trophy className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-lg font-bold tracking-tight">Iron Labs Financial Intelligence Agent</h1>
              <p className="text-xs text-slate-400">AIOPL Track 1 &middot; Meeting War Room &middot; Multi-Agent Boardroom</p>
            </div>
          </div>
          <div className="flex gap-2">
            <a href="/submission_final.json" download>
              <Button size="sm" className="bg-gradient-to-r from-emerald-500 to-green-600 hover:from-emerald-400 hover:to-green-500 shadow-lg shadow-emerald-500/30">
                <Download className="w-4 h-4 mr-2" /> Submission JSON
              </Button>
            </a>
            <a href="/iron-labs.zip" download>
              <Button size="sm" className="bg-gradient-to-r from-amber-500 to-orange-600 hover:from-amber-400 hover:to-orange-500 shadow-lg shadow-orange-500/30">
                <Download className="w-4 h-4 mr-2" /> Project ZIP
              </Button>
            </a>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8 space-y-8">
        <div className="grid md:grid-cols-3 gap-4">
          <Card className="bg-slate-900/60 border-slate-800">
            <CardHeader className="pb-2">
              <CardDescription className="text-slate-400">Files</CardDescription>
              <CardTitle className="text-3xl text-white">{fileCount}</CardTitle>
            </CardHeader>
            <CardContent className="text-xs text-slate-500">{pyCount} Python modules &middot; {(totalBytes / 1024).toFixed(1)} KB total</CardContent>
          </Card>
          <Card className="bg-slate-900/60 border-slate-800">
            <CardHeader className="pb-2">
              <CardDescription className="text-slate-400">Sub-Agents</CardDescription>
              <CardTitle className="text-3xl text-white">5</CardTitle>
            </CardHeader>
            <CardContent className="text-xs text-slate-500">Planner &middot; Researcher &middot; Calculator &middot; Synthesizer &middot; Critic</CardContent>
          </Card>
          <Card className="bg-slate-900/60 border-slate-800">
            <CardHeader className="pb-2">
              <CardDescription className="text-slate-400">Tools</CardDescription>
              <CardTitle className="text-3xl text-white">5</CardTitle>
            </CardHeader>
            <CardContent className="text-xs text-slate-500">SEC EDGAR &middot; yfinance &middot; calculator &middot; Tavily &middot; ChromaDB</CardContent>
          </Card>
        </div>

        <Card className="bg-slate-900/60 border-slate-800">
          <CardHeader>
            <CardTitle className="flex items-center gap-2 text-white"><Brain className="w-5 h-5 text-amber-400" /> Pipeline Architecture</CardTitle>
            <CardDescription className="text-slate-400">Every question flows through this 5-stage boardroom.</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex flex-wrap items-center gap-2">
              {[
                { name: 'Planner', desc: 'Classify + decompose', icon: GitBranch, color: 'from-blue-500 to-cyan-500' },
                { name: 'Researcher', desc: 'Tools + RAG', icon: Search, color: 'from-violet-500 to-purple-500' },
                { name: 'Calculator', desc: 'sympy math', icon: Cpu, color: 'from-emerald-500 to-teal-500' },
                { name: 'Synthesizer', desc: 'Rubric-friendly output', icon: Sparkles, color: 'from-amber-500 to-orange-500' },
                { name: 'Critic', desc: 'Audit + revise', icon: Wrench, color: 'from-pink-500 to-rose-500' },
              ].map((s, i, arr) => (
                <div key={s.name} className="flex items-center">
                  <div className={`px-4 py-3 rounded-lg bg-gradient-to-br ${s.color} shadow-lg min-w-[150px]`}>
                    <div className="flex items-center gap-2 text-white font-semibold text-sm">
                      <s.icon className="w-4 h-4" />
                      {s.name}
                    </div>
                    <div className="text-xs text-white/80 mt-1">{s.desc}</div>
                  </div>
                  {i < arr.length - 1 && <ChevronRight className="w-5 h-5 text-slate-500 mx-1" />}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Tabs defaultValue="code" className="w-full">
          <TabsList className="bg-slate-900/60 border border-slate-800">
            <TabsTrigger value="code">Code Explorer</TabsTrigger>
            <TabsTrigger value="data">Dataset Sample</TabsTrigger>
            <TabsTrigger value="setup">Run Instructions</TabsTrigger>
          </TabsList>

          <TabsContent value="code" className="mt-4">
            <div className="grid grid-cols-12 gap-4">
              <Card className="col-span-4 bg-slate-900/60 border-slate-800 h-[640px]">
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm text-white flex items-center gap-2"><Folder className="w-4 h-4 text-amber-500" /> Project tree</CardTitle>
                </CardHeader>
                <ScrollArea className="h-[570px]">
                  <div className="px-2 pb-4">
                    {visible.map((n) => (
                      <TreeNode key={n.path} node={n} depth={n.depth} open={open} toggle={toggle} onSelect={loadFile} selected={selected} />
                    ))}
                  </div>
                </ScrollArea>
              </Card>

              <Card className="col-span-8 bg-slate-900/60 border-slate-800 h-[640px] overflow-hidden">
                <CardHeader className="pb-2 flex flex-row items-center justify-between space-y-0">
                  <CardTitle className="text-sm font-mono text-white flex items-center gap-2"><FileCode className="w-4 h-4 text-blue-400" /> {selected || 'Pick a file'}</CardTitle>
                  <Button variant="ghost" size="sm" onClick={copy} disabled={!content}>
                    {copied ? <Check className="w-3.5 h-3.5 mr-1" /> : <Copy className="w-3.5 h-3.5 mr-1" />} {copied ? 'Copied!' : 'Copy'}
                  </Button>
                </CardHeader>
                <ScrollArea className="h-[570px]">
                  <pre className="text-xs text-slate-300 px-4 pb-6 font-mono leading-relaxed whitespace-pre-wrap break-words">
                    {loading ? 'Loading...' : content || 'Select a file to view'}
                  </pre>
                </ScrollArea>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="data" className="mt-4">
            <Card className="bg-slate-900/60 border-slate-800">
              <CardHeader>
                <CardTitle className="text-white flex items-center gap-2"><Database className="w-5 h-5 text-emerald-400" /> Hackathon Training Set</CardTitle>
                <CardDescription className="text-slate-400">{trainSample.count} Q&amp;A rows with rubric criteria. First 5 below.</CardDescription>
              </CardHeader>
              <CardContent className="space-y-3">
                {trainSample.sample.map((row, i) => (
                  <div key={i} className="border border-slate-800 rounded-lg p-4 bg-slate-950/40">
                    <div className="text-xs text-amber-400 mb-1">Q{i + 1}</div>
                    <div className="text-sm text-slate-200 mb-2">{row.input}</div>
                    <div className="text-xs text-slate-500 font-mono break-all">{(row.answer || '').slice(0, 220)}{(row.answer || '').length > 220 ? '...' : ''}</div>
                  </div>
                ))}
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="setup" className="mt-4">
            <Card className="bg-slate-900/60 border-slate-800">
              <CardHeader>
                <CardTitle className="text-white">Run locally in 4 steps</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4 text-sm">
                {[
                  { step: '1. Download + extract', cmd: 'unzip iron-labs.zip && cd iron-labs' },
                  { step: '2. Install deps', cmd: 'python -m venv .venv && source .venv/bin/activate\npip install -r requirements.txt' },
                  { step: '3. Configure API keys', cmd: 'cp .env.example .env\n# edit .env and add IRONLABS_API_KEY (and TAVILY_API_KEY if using tools)' },
                  { step: '4a. Smoke test', cmd: 'python -m scripts.run_agent --question "What is the 3 year revenue CAGR for Palantir?"' },
                  { step: '4b. Score on train subset', cmd: 'python -m scripts.run_agent --dataset data/train.json --limit 10 --score' },
                  { step: '4c. Generate final submission', cmd: 'python -m scripts.generate_submission\n# writes submissions/submission_final.json' },
                ].map((s) => (
                  <div key={s.step}>
                    <div className="text-xs uppercase tracking-wider text-amber-400 mb-1">{s.step}</div>
                    <pre className="bg-slate-950 border border-slate-800 rounded p-3 text-xs text-emerald-300 font-mono overflow-x-auto">{s.cmd}</pre>
                  </div>
                ))}
                <div className="pt-2 flex flex-wrap gap-2">
                  <Badge variant="outline" className="border-amber-500/40 text-amber-400">Model: qwen/qwen3.5-9b</Badge>
                  <Badge variant="outline" className="border-blue-500/40 text-blue-400">Multi-agent</Badge>
                  <Badge variant="outline" className="border-emerald-500/40 text-emerald-400">Tools enabled</Badge>
                  <Badge variant="outline" className="border-pink-500/40 text-pink-400">Critic loop</Badge>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>

        <footer className="text-center text-xs text-slate-500 py-6">
          Built for AIOPL Track 1 &middot; Iron Labs Hackathon &middot; Member 1 (Agentic) + Member 3 (Data &amp; Tools)
        </footer>
      </main>
    </div>
  );
}
