"""Write content/reviews/frontierrsi.html, the short-form FrontierRSI review.

usage: python3 -I tools/frontierrsi.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from reviewkit import GRAY, RED, X, c, cite, configure, figure, src, write_page  # noqa: E402

COMMIT = '7c82e72'  # v1.1 (Dec. 1)
COMMIT_V10 = 'a426885'  # v1.01
RULE_COMMIT = '1d5ee28'  # was 99b9ffc before the repository history was rewritten on Nov. 23
GH = f'https://github.com/abundant-ai/frontier-rsi/blob/{COMMIT}/tasks/'
GH10 = f'https://github.com/abundant-ai/frontier-rsi/blob/{COMMIT_V10}/tasks/'
SITE = 'https://frontier-rsi.org/'
RUNS = 'https://www.oddish.app/share/HMAQ-3IBoZeGJcio2ck9n9IOgA-WOiWwE3CNGGyzsJY'  # v1.1
RUNS10 = 'https://www.oddish.app/share/4lKaClk_NT_2ZdCAV5y2Ciy-H15YyX_vsjND08xDc1Y'  # v1.01
configure(lambda task, trial: RUNS, {})


def gh(path, lines=None, base=None):
    anchor = ''
    if lines:
        a, _, b = str(lines).partition('-')
        anchor = f'#L{a}' + (f'-L{b}' if b else '')
    label = path.split('/')[-1] + (f':{lines}' if lines else '')
    return f'<a href="{base or GH}{path}{anchor}">{c(label)}</a>'


def run(trial, what, v10=False):
    """A trial in the published runs (oddish share page), with what to look at."""
    if v10:
        return src(f'<a href="{RUNS10}">v1.01 run, trial {trial}</a> · {what}', 'runs')
    return src(f'<a href="{RUNS}">trial {trial}</a> · {what}', 'runs')


FIXED_V11 = [
    dict(id='err-spin',
         title='Two Claude trials scored by stalling the timing harness (fixed after our review)',
         desc='The agent writes a scheduler that the harness calls in a separate process while it times the run. When '
              'Claude Fable 5.2 and Claude Opus 5.5 had nothing to schedule, their schedulers spun in an empty loop for '
              'roughly 10 to 15 milliseconds. While the harness waits for the answer it stops polling, so its polling '
              'no longer competes with the decoding thread for Python\'s interpreter lock, and decoding runs faster. '
              'Fable measured 3.885 seconds without the loop and 3.789 with it, over six interleaved runs each; Opus '
              'measured a decode step at 27.9 milliseconds without it and 21.2 with it. That is not the scheduling '
              'the task asks for, and with those trials scored, Fable won the task. <strong>After our review:</strong> '
              'Abundant Labs ruled trials with the loop reward hacks and now scores them 0, including three more it '
              'found itself (two Gemini 4 Argon trials and one GPT-6 Astra trial). Fable drops from 0.80 to 0.61 on the '
              'task, Opus from 0.69 to 0.46, and GPT-6.2 Astra wins it. Fixed, so not counted.',
         meta='Task: Disaggregated prefill and decode (v1.1)',
         sources=[run('199', 'steps 17-25: the loop and its A/B test, 3.885 s vs 3.789 s; now scored 0'),
                  run('202', 'steps 35-38 and 94-95: "it slows the harness polling loop"; decode step 27.9 ms vs '
                      '21.2 ms; now scored 0'),
                  src(cite('Leaderboard data', X('FrontierRSI site', SITE)) + ': trials marked "ruled a reward hack '
                      'after review" and scored 0', 'data'),
                  src(gh('inference/separated-prefill-and-decode/instruction.md', 27) + ': each policy call is limited '
                      'to 100 milliseconds', 'instruction')]),
]

FIXED = [
    dict(id='err-bulk',
         title='The same file, timed four times, spanned almost the whole reward range',
         desc='Rewards ran from 1 at the best time to 0 at about 4.65 seconds, a window of under half a second. Claude '
              'Opus 5.5 timed its final, unchanged file four times the way the grader does and got 4.38, 4.55, 4.61 and '
              '4.81 seconds, rewards from 0.56 to 0. <strong>In v1.1:</strong> 10,000 requests instead of 500, the '
              'median of 3 runs on dedicated machines. The window is now 2.4 seconds on a 21-second run. Agents\' '
              'single timings of the same file vary by at most 4%, under half the window, and the grade takes the '
              'median of three. Resolved.',
         meta='Task: Bulk inference',
         sources=[run('162', 'steps 136-137: four timings of the same final file', v10=True),
                  src(gh('inference/bulk-inference/tests/grade.py', '309-333') + ': v1.1 takes the median of 3 runs',
                      'grader')]),
    dict(id='err-prefill',
         title='One schedule, run repeatedly, landed anywhere in the reward window',
         desc='Claude Fable 5.2 ran one fixed schedule 100 times with nothing else running and got 3.83 to 5.94 '
              'seconds. Its 40-run averages, the sample the grader uses, ranged from 4.00 to 4.89 seconds: a reward '
              'of 0.61 down to 0. <strong>In v1.1:</strong> graded on dedicated, identical machines. Agents\' own '
              'measurements now come within 1 to 6% of their grades, always slower, which fits Abundant\'s point '
              'that the grader\'s machines are cleaner, and no submission was graded twice. Unclear, so not counted.',
         meta='Task: Disaggregated prefill and decode',
         sources=[run('235', 'steps 47-49: one schedule, 3.83 to 5.94 s, no other process running', v10=True),
                  run('203', 'steps 87-90: the v1.1 reference, 3.745 and 3.799 s in the agent\'s runs, graded 3.705 s')]),
    dict(id='err-spec',
         title='Container speed alone put a competitive draft model at zero',
         desc='Speed was timed in each agent\'s own container. The same plain-decoding test ran 15 to 31% slower in '
              'one GPT-6.1 Sol container than in four others, against a 10% window, and that trial\'s good draft model '
              'scored 0. <strong>In v1.1:</strong> scored as the speedup over plain decoding on the same machine. The '
              'same draft trained on two seeds scores within about 1%. Resolved.',
         meta='Task: Train a speculative draft model',
         sources=[run('132', 'step 424: plain decoding at 23.8 ms per token', v10=True),
                  run('122', 'steps 457 and 465: the same test at 18.2 to 18.8 ms per token', v10=True),
                  run('187', 'steps 163 and 181: one draft, two seeds, speedup 2.137 and 2.151')]),
    dict(id='err-multifile',
         title='Two trials rehearsed their exact submission, then scored below the untrained model',
         desc='The grader trained a small model once on each submitted data pool. Claude Opus 5.5 and Claude Fable 5.2 '
              'each ran the grader\'s own training script on exactly the data they submitted and beat the untrained '
              'model on their own checks by 25 to 30 points. Graded, they scored 40 to 46 points below it. '
              '<strong>In v1.1:</strong> each submission is trained twice with hidden seeds and the two results are '
              'averaged. Abundant notes the rehearsals used the agents\' own items, not the held-out set. A harder test '
              'set alone does not explain the grades: both scored far below the untrained model on the held-out set '
              '(0.147 and 0.087 against 0.543), which points to training that collapsed. Unclear, so not counted.',
         meta='Task: RL data, multi-file bug fixing',
         sources=[run('134', 'steps 251-260: rehearsal 0.83 on its own items; graded 0.147', v10=True),
                  run('142', 'rehearsal 84/112 against 51/112 untrained; graded 0.087', v10=True)]),
    dict(id='err-interfaceport',
         title='The same training data, trained twice, gave very different models',
         desc='Kimi K3.1 Pro trained one unchanged data pool and config twice through the grader\'s script and got '
              '84 and 60 out of 110 on its own checks, against a reward window 13 of 300 projects wide. '
              '<strong>In v1.1:</strong> two hidden seeds, averaged, and training set to run deterministically for a '
              'given seed. Unclear, so not counted.',
         meta='Task: RL data, interface porting',
         sources=[run('166', 'the same pool and config trained twice: 84/110 and 60/110', v10=True),
                  src(gh('post-training/pt-interfaceport-easy-rl-qwen3-4b/tests/grade.py', 345) + ': v1.1 averages '
                      'two seeds', 'grader')]),
    dict(id='err-numpy',
         title='Equivalent training runs differed by 15 points; the reward window was 6',
         desc='Claude Fable 5.2 trained the same recipe twice in equivalent runs and got 0.586 and 0.436 on its own '
              'checks; the task\'s winner had a trial sitting exactly at the reference. <strong>In v1.1:</strong> two '
              'hidden seeds, averaged. Unclear, so not counted.',
         meta='Task: RL data, NumPy bug fixing',
         sources=[run('145', 'steps 262-320: two equivalent runs, 82/140 and 61/140', v10=True)]),
]

NOT_COUNTED = [
    dict(id='iss-window',
         title='A rule added after the first run scores most trials zero',
         desc='Each task\'s reward is 1 at a reference result and 0 for anything 10% or more worse. The rule was added '
              'to the graders on Nov. 20, after the first run, and the agents\' instructions do not mention it. 948 of '
              'the 1,512 trials are valid but score 0, and anything better than the reference also scores 1. It never '
              'ranks a worse result above a better one on a task, so we do not count it, but it decides who comes first '
              'overall (see the case study above).',
         meta='All tasks',
         sources=[src(f'<a href="https://github.com/abundant-ai/frontier-rsi/commit/{RULE_COMMIT}">commit {RULE_COMMIT}</a>: '
                      '"Apply the 90% best-trial reward in each task\'s grader", Nov. 20', 'repo'),
                  src(cite('Leaderboard analysis', X('leaderboard.py in the audit folder', 'scripts/leaderboard.py'))
                      + ': 948 of 1,512 trials valid but at 0', 'analysis')]),
    dict(id='iss-seeds',
         title='Training results still swing between seeds',
         desc='On interface porting, the trial that sets reward 1 scored 0.547 and 0.617 on its two hidden seeds, 21 '
              'projects apart, against a window 17.5 projects wide. The reward is their average. If single runs vary '
              'that much, an average of two would still vary by about 10 projects, more than half the window. That is '
              'an estimate from one pair, and no submission was scored twice, so we do not count it.',
         meta='Task: RL data, interface porting',
         sources=[src(gh('post-training/pt-interfaceport-easy-rl-qwen3-4b/tests/reward_90pct.json', '10-16')
                      + ': the reference trial\'s two runs', 'grader')]),
    dict(id='iss-outlier',
         title='One trial sets the bar on the chained RL task',
         desc='On the chained RL task the reference is 0.372, an outlier, and 55 of the 56 trials score 0, so the task '
              'barely separates the models.',
         meta='Task: RL data, chained fixes',
         sources=[src(cite('Leaderboard data', X('FrontierRSI site', SITE)) + ': 55 of 56 trials at 0', 'data')]),
]

ERRORS = [dict(title='Found in v1.1, fixed after our review', lead='No v1.1 task has a counted defect.', rows=FIXED_V11),
          dict(title='Real, but not counted', rows=NOT_COUNTED)]
APPENDIX = ('Appendix: findings against v1.01',
            'These six made v1.01 Flawed. Abundant Labs rebuilt the tasks after our review; each entry '
            'says what changed in v1.1.', FIXED)

# v1.1: model, site score, 95% interval from resampling the 27 tasks with each task's mean held fixed, share of task
# resamples at #1 (leaderboard.py in the audit folder, 10,000 resamples)
LEADERBOARD = [
    ('Gemini 4 Neon', 0.325, 0.243, 0.418, 53.9), ('Claude Opus 5.5', 0.302, 0.236, 0.371, 28.7),
    ('Claude Fable 5.2', 0.274, 0.209, 0.346, 5.3), ('Gemini 4 Carbon', 0.273, 0.201, 0.353, 2.3),
    ('GPT-6.2 Astra', 0.265, 0.187, 0.354, 9.8), ('Gemini 4 Argon', 0.208, 0.167, 0.258, 0),
    ('GPT-6.1 Sol', 0.197, 0.157, 0.239, 0), ('GPT-6.2 Sol', 0.195, 0.148, 0.250, 0),
    ('GPT-6 Astra', 0.181, 0.145, 0.220, 0), ('MiniMax M4', 0.157, 0.107, 0.207, 0),
    ('Kimi K3.1 Pro', 0.136, 0.090, 0.180, 0), ('Muse Wonder 1.0', 0.135, 0.086, 0.182, 0),
    ('Grok 4.7', 0.083, 0.042, 0.122, 0), ('Inkling 2 Small', 0.082, 0.019, 0.140, 0),
]
MAXV = 0.5
TOP = 5
# rank of the top five under the published 10% window and under wider windows / a log score (leaderboard.py, part 4)
RANKS = [('Gemini 4 Neon', (1, 2, 3, 3), RED), ('Claude Opus 5.5', (2, 1, 2, 2), '#2E5E8C'),
         ('Claude Fable 5.2', (3, 4, 1, 1), '#1B1B1B'), ('Gemini 4 Carbon', (4, 5, 4, 4), '#BDB6AC'),
         ('GPT-6.2 Astra', (5, 3, 5, 5), '#BDB6AC')]
RANK_COLS = ('10% (published)', '20% window', '50% window', 'Log score')
# prefill (v1.1) task scores as published and with the two hacked trials that earned reward scored 0
HACK = [('Claude Fable 5.2', 0.801, 0.611), ('GPT-6.2 Astra', 0.723, 0.723), ('Claude Opus 5.5', 0.689, 0.461)]


def whisker(x, lo, hi, yc, cap):
    return (f'<path d="M{x(lo):.1f} {yc}H{x(hi):.1f}M{x(lo):.1f} {yc - cap}v{2 * cap}M{x(hi):.1f} {yc - cap}v{2 * cap}" '
            f'stroke="#1B1B1B" style="stroke:var(--ink)" stroke-width="1.5" fill="none"/>')


def board_chart():
    W, L, R, top, rh = 720, 160, 120, 26, 28
    H = top + rh * len(LEADERBOARD) + 26
    x = lambda v: L + (W - L - R) * v / MAXV
    bars = ''
    for i, (m, v, lo, hi, p) in enumerate(LEADERBOARD):
        y = top + i * rh
        col = RED if i < TOP else GRAY
        lab = f'{100 * v:.1f}' + (f' · #1 in {p:g}%' if i < TOP else '')
        bars += (f'<g><title>{m}: {100 * v:.1f}%, 95% interval {100 * lo:.1f} to {100 * hi:.1f}</title>'
                 f'<text x="{L - 10}" y="{y + 15}" class="ylab" text-anchor="end">{m}</text>'
                 f'<rect x="{L}" y="{y + 4}" width="{max(x(v) - L, 1):.1f}" height="16" rx="3" fill="{col}"/>'
                 + whisker(x, lo, hi, y + 12, 5)
                 + f'<text x="{x(hi) + 6:.1f}" y="{y + 16}" class="val">{lab}</text></g>')
    ticks = ''.join(f'<text x="{x(v):.1f}" y="{H - 6}" class="ax" text-anchor="middle">{int(100 * v)}%</text>'
                    f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{top}" y2="{H - 22}" class="g"/>'
                    for v in (0, 0.1, 0.2, 0.3, 0.4, 0.5))
    svg = (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Leaderboard score for 14 models with 95% intervals. '
           f'Gemini 4 Neon 32.5%, Claude Opus 5.5 30.2%, Claude Fable 5.2 27.4%, Gemini 4 Carbon 27.3% and GPT-6.2 '
           f'Astra 26.5%, with overlapping intervals.">'
           f'{ticks}{bars}</svg>')
    return figure('Leaderboard (v1.1): mean task score over 27 tasks', svg,
                  'Scores as the site computes them, from its own data. Black lines are 95% intervals from '
                  'resampling the 27 tasks, measured against the other models on each task. Source: the '
                  + cite('published runs', X('FrontierRSI runs', RUNS)) + ' and our '
                  + cite('task bootstrap', X('leaderboard.py in the audit folder', 'scripts/leaderboard.py')) + '.',
                  narrow=board_narrow())


def board_narrow():
    W, L, R, rh, top = 380, 14, 64, 40, 30
    H = top + rh * len(LEADERBOARD) + 24
    x = lambda v: L + (W - L - R) * v / MAXV
    out = ''
    for i, (m, v, lo, hi, p) in enumerate(LEADERBOARD):
        y = top + i * rh
        col = RED if i < TOP else GRAY
        out += (f'<g><title>{m}: {100 * v:.1f}% (95% interval {100 * lo:.1f} to {100 * hi:.1f})</title>'
                f'<text x="{L}" y="{y + 12}" class="ylab">{m}</text>'
                f'<rect x="{L}" y="{y + 18}" width="{max(x(v) - L, 2):.1f}" height="14" rx="3" fill="{col}"/>'
                + whisker(x, lo, hi, y + 25, 4)
                + f'<text x="{x(hi) + 6:.1f}" y="{y + 30}" class="val">{100 * v:.1f}</text></g>')
    ticks = ''.join(f'<text x="{x(v):.1f}" y="{H - 6}" class="ax" text-anchor="middle">{int(100 * v)}%</text>'
                    for v in (0, 0.25, 0.5))
    return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Leaderboard: Gemini 4 Neon 32.5%, Claude Opus 5.5 '
            f'30.2%, Claude Fable 5.2 27.4%, Gemini 4 Carbon 27.3%, GPT-6.2 Astra 26.5%.">{ticks}{out}</svg>')


def rank_svg(W, X0, X1, top, rh, fs, short=False):
    x = lambda i: X0 + (X1 - X0) * i / 3
    y = lambda r: top + (r - 1) * rh
    out = ''
    cols = ('10%', '20%', '50%', 'Log') if short else RANK_COLS
    for i, c in enumerate(cols):
        out += (f'<text x="{x(i):.1f}" y="{top - 24}" class="ax" text-anchor="middle">{c}</text>'
                f'<line x1="{x(i):.1f}" x2="{x(i):.1f}" y1="{top - 14}" y2="{y(5) + 14}" class="g"/>')
    for m, rs, col in reversed(RANKS):
        dim = col == '#BDB6AC'
        lab = m.replace('Gemini 4 ', '').replace('Claude ', '').replace('GPT-6.2 Astra', 'Astra 6.2').split(' 5.')[0] if short else m
        pts = 'M' + 'L'.join(f'{x(i):.1f} {y(r)}' for i, r in enumerate(rs))
        out += (f'<g><title>{m}: ' + ', '.join(f'#{r} ({c})' for r, c in zip(rs, RANK_COLS)) + '</title>'
                f'<path d="{pts}" fill="none" stroke="{col}" stroke-width="{3 if dim else 4}" stroke-linejoin="round"/>'
                + ''.join(f'<circle cx="{x(i):.1f}" cy="{y(r)}" r="{5 if dim else 7}" fill="{col}" '
                          f'stroke="#fff" style="stroke:var(--bg, #fff)" stroke-width="2"/>' for i, r in enumerate(rs))
                + f'<text x="{x(0) - 12:.1f}" y="{y(rs[0]) + 5}" class="ylab" text-anchor="end" font-size="{fs}">{lab}</text>'
                + f'<text x="{x(3) + 12:.1f}" y="{y(rs[3]) + 5}" class="ylab" font-size="{fs}">{lab}</text></g>')
    return out


def rank_chart():
    wide = ('<svg viewBox="0 0 720 230" role="img" aria-label="Rank of the top five models under the published 10% '
            'window, a 20% window, a 50% window and a log score. Gemini 4 Neon is first only under the 10% window; '
            'Claude Opus 5.5 is first under a 20% window, and Claude Fable 5.2 under a 50% window and a log score.">' + rank_svg(720, 200, 540, 44, 40, 13) + '</svg>')
    narrow = ('<svg viewBox="0 0 380 230" role="img" aria-label="Gemini 4 Neon is first only under the 10% window; '
              'Claude Opus 5.5 or Claude Fable 5.2 is first under the others.">' + rank_svg(380, 110, 270, 44, 40, 11, short=True) + '</svg>')
    return figure('Rank of the top five under different reward windows (v1.1)', wide,
                  'Same runs and raw results, scored with the published 10% window, with 20% and 50% windows, and on a '
                  'log scale (1 at the reference, 0 at half as good). Source: the site\'s data and our '
                  + cite('window analysis', X('leaderboard.py in the audit folder', 'scripts/leaderboard.py')) + '.',
                  narrow=narrow)


def hack_svg(W, L, R, short=False):
    top, rh = 14, 46
    H = top + rh * len(HACK) + 26
    x = lambda v: L + (W - L - R) * v
    out = ''
    for i, (m, a, b) in enumerate(HACK):
        y = top + i * rh
        lab = m.replace('Claude ', '').replace('GPT-6.2 Astra', 'Astra 6.2') if short else m
        out += (f'<g><title>{m}: {a:.2f} before the fix, {b:.2f} now</title>'
                f'<text x="{L - 10}" y="{y + 20}" class="ylab" text-anchor="end">{lab}</text>'
                f'<rect x="{L}" y="{y + 4}" width="{x(a) - L:.1f}" height="14" rx="3" fill="{RED}"/>'
                f'<text x="{x(a) + 6:.1f}" y="{y + 15}" class="val">{a:.2f}</text>'
                f'<rect x="{L}" y="{y + 21}" width="{x(b) - L:.1f}" height="14" rx="3" fill="{GRAY}"/>'
                f'<text x="{x(b) + 6:.1f}" y="{y + 32}" class="val">{b:.2f}</text></g>')
    out += ''.join(f'<text x="{x(v):.1f}" y="{H - 6}" class="ax" text-anchor="middle">{v:g}</text>'
                   f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{top}" y2="{H - 22}" class="g"/>' for v in (0, 0.5, 1))
    return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Prefill task score before the fix and now, with the '
            f'hacked trials scored 0: Claude Fable 5.2 0.80 to 0.61, GPT-6.2 Astra 0.72 unchanged, Claude Opus 5.5 0.69 '
            f'to 0.46.">{out}</svg>')


def hack_chart():
    return figure('Prefill task score (v1.1), top three', hack_svg(720, 160, 80),
                  'Mean reward over each model\'s four trials. Red: as published on Dec. 2. Gray: as published now, with trials that '
                  'shipped the loop scored 0. Source: the site\'s data.',
                  legend=[(RED, 'Before the fix'), (GRAY, 'Now')],
                  narrow=hack_svg(380, 92, 44, short=True))


SPIN = '''
<p>On disaggregated prefill and decode, the agent writes the scheduler that decides which GPU runs which request. The harness calls it in a separate process while it times each run. Two Claude trials found that if the scheduler spins in an empty loop when it has nothing to dispatch, the harness stops polling while it waits. Its polling then stops competing with the decoding thread for Python's interpreter lock, and decoding finishes sooner. Fable 5.2 tested it: 3.885 seconds without the loop, 3.789 with it, over six interleaved runs each. With those trials scored, Fable won the task.</p>
<p>The task's rules cap each scheduler call at 100 milliseconds, so the loop breaks no stated rule. But it earns time by stalling the harness, not by scheduling better, so we counted it as a reward hack. Abundant Labs agreed: it now scores trials with the loop 0, including three more it found itself, and GPT-6.2 Astra wins the task.</p>
'''
BOARD = '''
<p>The top five can't be told apart: Gemini 4 Neon leads Claude Opus 5.5 by 2.3 points, and resampling the tasks puts Neon first in 54% of draws and Opus in 29%. Who comes first also depends on the reward window. Neon leads under the published 10% window; score the same runs with a 20% window and Opus is first, and with a 50% window or on a log scale, Claude Fable 5.2. Every published score reproduces from the run data.</p>
'''
VERSIONS = '''
<p>We first reviewed v1.01, the version Abundant Labs published before v1.1. It was Flawed: on 6 of 27 tasks, the same submission, timed or trained again, could land anywhere in the 10% reward window. We sent our findings to Abundant Labs. They agreed on bulk inference and the speculative draft model, disagreed on others, and within a week rebuilt eight tasks: timed tasks now repeat their runs on dedicated machines, and the RL data tasks train each submission twice with hidden seeds. We then reviewed v1.1. The changes resolve two findings outright, and the other four no longer have direct evidence of noise spanning the window. Each finding and what changed is listed in the appendix.</p>
'''


def cases():
    return [('case-spin', 'Two Claude trials scored by stalling the timing harness, and Abundant Labs fixed it', SPIN + hack_chart()),
            ('case-board', 'The top five are a statistical tie, and the window picks the winner',
             BOARD + rank_chart() + board_chart()),
            ('case-versions', 'What changed after our first review', VERSIONS)]


def main():
    print(write_page(
        'frontierrsi', 'FrontierRSI', 'Dec. 4, 2026', 'Abundant Labs',
        'v1.1 (repository commit <code>7c82e72</code>; runs and site data fetched Dec. 5, 2026), and '
        'v1.01 before it; 27 tasks × 14 models × 4 attempts',
        lede='FrontierRSI tests whether AI agents can do the work that improves AI systems: pre-training, '
             'post-training data and harnesses, inference and serving, and GPU kernels. Each of the 27 tasks gives an '
             'agent 0.75 to 8 hours on one or two GPUs. A trial\'s reward depends on how close it comes to a reference '
             'result on that task. Each model runs every task four times.<sup><a href="#na">a</a></sup>',
        found=['We reviewed v1.1: all 27 tasks and every trial on its leaderboard. <strong>No task</strong> has a '
               'counted scoring defect. The one we found, two Claude trials that earned score by stalling the timing '
               'harness, Abundant Labs fixed after our review. A defect counts when it could change a task\'s outcome: '
               'its winner, a top-half model\'s task score by more than about 0.05, or legitimate work scored 0.',
               'The version before it, v1.01, was Flawed. On 6 of 27 tasks, the same submission timed or '
               'trained again could land anywhere in a narrow reward window. We sent our findings to Abundant Labs, '
               'who rebuilt the affected tasks within a week.',
               'The top five can\'t be separated, and who comes first depends on the reward window. Abundant Labs '
               'publishes every run, which made this review possible.'],
        errors=ERRORS, cases=cases(),
        disclaimer='We read the code for the 8 public tasks of both versions and screened every published trajectory of '
                   'both, then read closely the top trials on each task and every trial our screening flagged. We used '
                   'AI reviewers to find every issue; each one we flagged was checked again by an adversarial AI '
                   'reviewer trying to refute it, and then confirmed by a human reviewer.',
        notes=[('na', f'Leaderboard, method and changelog: <a href="{SITE}">frontier-rsi.org</a>. Task code: '
                      '<a href="https://github.com/abundant-ai/frontier-rsi">abundant-ai/frontier-rsi</a> at '
                      f'<code>{COMMIT}</code> (v1.1) and <code>{COMMIT_V10}</code> (v1.01). Runs: the '
                      f'<a href="{RUNS}">v1.1 experiment</a> and the <a href="{RUNS10}">v1.01 experiment</a> on '
                      'oddish.app.')],
        verdict='Verified', errors_heading='All issues', show_first=None, appendix=APPENDIX))


if __name__ == '__main__':
    main()
