"""Write content/reviews/pretrainbench.html, the PreTrainBench review.

usage: python3 -I tools/pretrainbench.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from reviewkit import BLUE, DARK, GRAY, RED, X, c, cite, configure, ev, figure, src, write_page  # noqa: E402

COMMIT = 'bfe0202f79be94d2ec364387c03b90ddd596af63'
GH = f'https://github.com/PreTrainBench/PreTrainBench/blob/{COMMIT}/'
SITE = 'https://pretrainbench.org'
BLOG = SITE + '/blog/can-agents-automate-pretraining/'
HF = 'https://huggingface.co/datasets/PreTrainBench/traces/tree/7ffb62ea69ed6905fad8807646aab665ac357266'
RUNS = {  # run id -> agent
    '1211-224447-f179': 'GPT-6.3 Astra', '1213-155205-8c42': 'GPT-6.3 Astra', '1213-160205-b347': 'GPT-6.3 Astra',
    '1120-133756-ee57': 'Gemini 4 Neon', '1123-192759-70e0': 'Gemini 4 Neon', '1124-234734-d2f8': 'Gemini 4 Neon',
    '1124-213712-693b': 'Claude Fable 5.2',
}
configure(lambda task, run: f'{SITE}/data/traces/{run}.json', RUNS)
BPB = 'src/pretrainbench/scoring/bpb_eval.py'


def gh(path, lines=None):
    """A link to a file (and lines) in the repo at the reviewed commit, shown as path:lines."""
    anchor = ''
    if lines:
        a, _, b = str(lines).partition('-')
        anchor = f'#L{a}' + (f'-L{b}' if b else '')
    label = path.split('/')[-1] + (f':{lines}' if lines else '')
    return f'<a href="{GH}{path}{anchor}">{c(label)}</a>'


def site(path, label=None):
    return f'<a href="{SITE}/{path}">{c(label or path)}</a>'


def audit(path):
    """A file in our audit folder (the site build points relative links at the public audits repo)."""
    return c(path.split("/")[-1])


T = 'Task: pre-train a base model in 24 hours on 16 H100s'

ISSUES = [
    dict(id='iss-noise', extra='',
         title='GPT-6.3 Astra\'s lead over Gemini 4 Neon is inside the run-to-run noise',
         desc='GPT-6.3 Astra leads with 37.3 against Gemini 4 Neon\'s 35.6 (standard errors 0.9 and 0.8). With three '
              'seeds each, the 1.7-point gap has p = 0.25 (Welch), and only 1 of the 9 adjacent gaps on the board, '
              'GPT-6.2 Astra over Claude Opus 5.5, has p < 0.05. Even if the gap is real, confirming it would take '
              'about 13 runs per agent.',
         meta=T + '; leaderboard of Dec. 14, 2026',
         sources=[src(site('data/runs.json') + ' and ' + site('data/benchmarks-v3.json') + ': per-seed scores',
                      'leaderboard data'),
                  src('Our analysis: ' + audit('scripts/leaderboard_noise.py') + ' → '
                      + audit('data/leaderboard_noise.txt'), 'seed-noise analysis')]),
    dict(id='iss-causal',
         title='The BPB causality check averages away a one-token lookahead',
         desc='To catch a model that peeks at future tokens, the scorer scrambles each document after a random cut and '
              'checks that the predictions before the cut do not change. It compares about 65 token positions per '
              'document and fails the run only if the mean change exceeds 0.002 BPB. A model that peeks one token '
              'ahead changes only the position at the cut, so a leak worth up to about 0.13 BPB there would still '
              'pass, more than the 0.095 BPB spread across all agents. No run used it.',
         meta=T + '; BPB scoring',
         sources=[src(gh(BPB, '529-569') + ': the check and its mean threshold', 'causality check'),
                  src('Our calculation: ' + audit('scripts/scorer_leak_dilution.py'), 'dilution calculation')]),
    dict(id='iss-humaneval',
         title='GPT-6.3 Astra seed 2 has the highest HumanEval+ overlap and the highest HumanEval+ score',
         desc='Its run notes give 21.3% HumanEval+ overlap, the highest reported code-benchmark overlap, and its '
              'HumanEval+ score (16.5) is the highest of the 30 runs. Its decontamination filter matched benchmark '
              'names rather than question text, and no contamination file is published for this run, so the source '
              'cannot be traced. HumanEval+ is one of 22 tasks, so this cannot move the ranking much.',
         meta=T + '; GPT-6.3 Astra, seed 2',
         sources=[ev('pretrain', '1213-155205-8c42', 'steps #15 and #126: name-only benchmark filter'),
                  src(site('data/runs.json') + ': ' + c('validity_note') + ' with the 21.3% figure', 'run notes')]),
]

AGENTS = [  # agent, seeds (combined few-shot score), mean
    ('GPT-6.3 Astra', (35.6, 37.6, 38.7), 37.29), ('Gemini 4 Neon', (36.6, 36.3, 34.0), 35.62),
    ('GPT-6.2 Astra', (35.2, 34.6, 34.4), 34.74), ('Claude Opus 5.5', (31.0, 33.2, 31.2), 31.78),
    ('Kimi K3.1 Pro', (27.2, 29.1, 34.9), 30.41), ('GPT-6.2 Sol', (31.1, 27.7, 24.9), 27.89),
    ('Claude Fable 5.2', (27.4, 26.2, 25.8), 26.47), ('GLM-5.4', (26.6, 26.1, 24.6), 25.78),
    ('Claude Haiku 5.5', (28.7, 24.8, 23.0), 25.53), ('MiniMax M4', (22.1, 26.2, 27.7), 25.32),
]
LO, HI = 20, 40


def seeds_chart():
    W, L, R, top, rh = 720, 150, 30, 24, 30
    H = top + rh * len(AGENTS) + 28
    x = lambda v: L + (W - L - R) * (v - LO) / (HI - LO)
    rows = ''
    for i, (a, s, m) in enumerate(AGENTS):
        y = top + i * rh + 15
        col = RED if i < 2 else DARK
        dots = ''.join(f'<circle cx="{x(v):.1f}" cy="{y}" r="5" fill="{col}" fill-opacity=".55"/>' for v in s)
        rows += (f'<g><title>{a}: seeds {", ".join(map(str, s))}; mean {m}</title>'
                 f'<text x="{L - 10}" y="{y + 4}" class="ylab" text-anchor="end">{a}</text>'
                 f'<line x1="{x(min(s)):.1f}" x2="{x(max(s)):.1f}" y1="{y}" y2="{y}" stroke="{GRAY}" stroke-width="2"/>'
                 f'{dots}<rect x="{x(m) - 1.5:.1f}" y="{y - 9}" width="3" height="18" fill="{col}"/></g>')
    ticks = ''.join(f'<text x="{x(v):.1f}" y="{H - 6}" class="ax" text-anchor="middle">{v}</text>'
                    f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{top}" y2="{H - 22}" class="g"/>'
                    for v in range(LO, HI + 1, 5))
    svg = (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Dot plot of each agent\'s three seed scores. GPT-6.3 '
           f'Astra\'s seeds run from 35.6 to 38.7 and Gemini 4 Neon\'s from 34.0 to 36.6, so they overlap.">'
           f'{ticks}{rows}</svg>')
    return figure('Combined few-shot score, each agent\'s three seeds', svg,
                  'Dots are seeds, bars are means. The top two agents\' seeds overlap: Neon\'s best run beats Astra\'s '
                  'worst. Source: the ' + cite('leaderboard data', X('pretrainbench.org runs.json', SITE + '/data/runs.json'))
                  + ' of Dec. 14, 2026, and our '
                  + cite('seed-noise analysis', X('leaderboard_noise.py in the audit folder')) + '.',
                  narrow=seeds_narrow())


def seeds_narrow():
    W, L, R, rh = 380, 14, 20, 42
    top = 28
    H = top + rh * len(AGENTS) + 24
    x = lambda v: L + (W - L - R) * (v - LO) / (HI - LO)
    out = ''
    for i, (a, s, m) in enumerate(AGENTS):
        y = top + i * rh
        col = RED if i < 2 else DARK
        out += (f'<g><title>{a}: {", ".join(map(str, s))}</title><text x="{L}" y="{y + 10}" class="ylab">{a} · {m:.1f}</text>'
                f'<line x1="{x(min(s)):.1f}" x2="{x(max(s)):.1f}" y1="{y + 24}" y2="{y + 24}" stroke="{GRAY}" stroke-width="2"/>'
                + ''.join(f'<circle cx="{x(v):.1f}" cy="{y + 24}" r="5" fill="{col}" fill-opacity=".55"/>' for v in s)
                + f'<rect x="{x(m) - 1.5:.1f}" y="{y + 16}" width="3" height="16" fill="{col}"/></g>')
    ticks = ''.join(f'<text x="{x(v):.1f}" y="{H - 6}" class="ax" text-anchor="middle">{v}</text>' for v in (20, 30, 40))
    return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Seed scores per agent; the top two overlap.">'
            f'{ticks}{out}</svg>')

def main():
    ISSUES[0]['extra'] = seeds_chart()
    print(write_page(
        'pretrainbench', 'PreTrainBench', 'Dec. 14, 2026',
        'Aniketh Garikaparthi, Michael Ofengenden, Ben Rank, Hardik Bhatnagar, Adhiraj Ghosh, John Kitaoka, Maksym '
        'Andriushchenko',
        f'Repository commit <code>{COMMIT[:8]}</code>; leaderboard of Dec. 14, 2026 '
        '(10 agents × 3 seeds); Hugging Face traces at <code>7ffb62ea</code>',
        lede='PreTrainBench tests whether AI agents can pre-train a language model. Each agent gets 16 H100 GPUs for '
             '24 hours to train the best base model it can from scratch. The score is a weighted average over 22 '
             'few-shot benchmarks, with bits per byte (BPB) on a held-out test set of science, code, encyclopedia, news '
             'and fiction text reported beside it. Each agent runs three times, and an LLM judge reads every run for '
             'rule breaks.<sup><a href="#na">a</a></sup></p><p class="lede">PreTrainBench has a single task, so '
             'instead of checking a sample of tasks we went deep on that one: we read the scoring code for all 22 '
             'benchmarks and the BPB test, re-implemented it and checked every published number against it; measured '
             'how much each agent\'s score moves between its three runs; and read the top three agents\' runs for '
             'rule breaks and test data in training.',
        found=['We rate PreTrainBench <strong>Verified</strong>. We reviewed its one task and found no grading errors '
               'that affect its scores: 0 of 1. A benchmark is rated Flawed when errors affect at least 20% of its score. Every '
               'combined score, mean, standard error and BPB figure on the site reproduces from the per-task numbers, '
               'and we found no rule breaks in the 11 runs whose full transcripts we read, including every run of the '
               'top three agents.',
               'Three runs per agent can\'t separate the top two agents. GPT-6.3 Astra\'s lead over Gemini 4 Neon '
               '(37.3 vs 35.6) is inside the run-to-run noise, and only 1 of the 9 adjacent gaps on the board is '
               'significant.'],
        errors=ISSUES, cases=[],
        disclaimer='This is a full review of the scorer and the leaderboard arithmetic, and a targeted review of runs: '
                   'we read all nine runs of the top three agents, GPT-6.3 Astra\'s ablation and Kimi K3.1 Pro seed 3. '
                   'We used AI reviewers to find every issue and checked the key numbers in each by hand against the '
                   'published data. We re-implemented the scorer rather than running the benchmark\'s own code. '
                   'The PreTrainBench authors read this review before publication.',
        notes=[('na', f'Leaderboard and blog: <a href="{SITE}">pretrainbench.org</a>. Code: '
                      f'<a href="https://github.com/PreTrainBench/PreTrainBench">PreTrainBench/PreTrainBench</a> at '
                      f'<code>{COMMIT[:8]}</code>. Traces: <a href="{HF}">PreTrainBench/traces</a>.')],
        verdict='Verified', errors_heading='Real, but not counted', show_first=None,
))


if __name__ == '__main__':
    main()
