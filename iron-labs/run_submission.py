import asyncio, os, sys, json, time
sys.path.insert(0, '.')
os.environ['IRONLABS_API_KEY'] = 'sk_TsH0q0DQsq7TTAoN7iDj43gf2Bj5FiOA'
os.environ['EMERGENT_LLM_KEY'] = 'sk-emergent-fB8E5A7802c28657b9'
os.environ['LLM_PROVIDER'] = 'emergent'
os.environ['USE_TOOLS'] = 'false'
os.environ['USE_CRITIC'] = 'false'
os.environ['CONCURRENT_REQUESTS'] = '5'

async def main():
    from agent.orchestrator import answer_question
    with open('data/test.json') as f:
        test = json.load(f)
    inputs = [r['input'] for r in test]
    print(f'Running {len(inputs)} questions in parallel batches...', flush=True)
    t0 = time.time()
    sem = asyncio.Semaphore(5)
    async def one(i, q):
        async with sem:
            try:
                ans = await answer_question(q)
                print(f'  [{i+1}/{len(inputs)}] done in {time.time()-t0:.0f}s', flush=True)
                return ans
            except Exception as e:
                print(f'  [{i+1}] ERROR: {str(e)[:80]}', flush=True)
                return 'unknown'
    results = await asyncio.gather(*(one(i, q) for i, q in enumerate(inputs)))
    dt = time.time() - t0
    print(f'\nCompleted in {dt:.1f}s', flush=True)
    with open('submissions/submission_final.json', 'w') as f:
        json.dump(results, f, indent=2)
    print(f'Wrote submissions/submission_final.json ({len(results)} answers)', flush=True)
    
asyncio.run(main())
