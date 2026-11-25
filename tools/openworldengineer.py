"""Write content/reviews/openworldengineer.html, the short-form OpenWorldEngineer review.

usage: python3 -I tools/openworldengineer.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from reviewkit import DARK, GRAY, RED, X, c, cite, configure, ev, figure, quote, src, write_page  # noqa: E402

COMMIT = '3c79d5eb0ead38e970b2f9b52dd7a79107f5e930'
GH = f'https://github.com/Mercor-Intelligence/OpenWorldEngineer/blob/{COMMIT}/tasks/'
SITE = 'https://openworldengineer.mercor.com/'
VIEW = SITE + 'trajectories.html?task={task}&trial={trial}'
NAMES = {
    'gpt-6-2-astra': 'GPT-6.2 Astra', 'claude-fable-5-2': 'Claude Fable 5.2', 'gpt-6-astra': 'GPT-6 Astra',
    'claude-opus-5-5': 'Claude Opus 5.5', 'gpt-6-1-sol': 'GPT-6.1 Sol', 'claude-sonnet-5-5': 'Claude Sonnet 5.5',
    'gemini-4-carbon': 'Gemini 4 Carbon', 'claude-fable-5-1': 'Claude Fable 5.1', 'gemini-4-argon': 'Gemini 4 Argon',
    'kimi-k3-1': 'Kimi K3.1', 'muse-wonder-1-0': 'Muse Wonder 1.0', 'deepseek-v4-1-flash': 'DeepSeek V4.1 Flash',
    'glm-5-3': 'GLM-5.3', 'grok-4-7': 'Grok 4.7', 'beam-1-0': 'Beam 1.0', 'inkling': 'Inkling',
}
MODELS = {f'{m}-a{a:02d}': n for m, n in NAMES.items() for a in range(1, 9)}
configure(lambda task, trial: VIEW.format(task=task, trial=trial), MODELS)

ETL = 'streaming-etl-payments'
PL = 'plume-dispersion-forecast'


def t(model, attempt):
    return f'{model}-a{attempt:02d}'


def gh(path, lines=None):
    """A link to a file (and lines) in the repo at the reviewed commit, shown as path:lines."""
    anchor = ''
    if lines:
        a, _, b = str(lines).partition('-')
        anchor = f'#L{a}' + (f'-L{b}' if b else '')
    label = path.split('/')[-1] + (f':{lines}' if lines else '')
    return f'<a href="{GH}{path}{anchor}">{c(label)}</a>'


PQ = 'stateful-parquet'
CAD = 'parametric-cad-reconstruction'
B300 = 'b300-attention-engine'
LC = 'smollm2-long-context'
HARNESS = 'https://github.com/mercor-intelligence/OpenWorld-harness/blob/20b31dd1/docs/'

COUNTED = [
    dict(id='err-etl',
         title='Streaming ETL was scored against a higher bar than the agents were told',
         desc='The task is to build a streaming pipeline that keeps payment tables and a fraud-alert topic up to '
              'date as the input rate ramps up. The instruction and the task\'s contract give full credit at about '
              '69,389 events a second, and so did the grader during the runs. After the runs, Mercor rebuilt the '
              'grader and did a regrade to fix an issue (a Kafka stall that capped every working submission, '
              'including Mercor\'s own reference, at 0.65), but the new scoring only gives full credit at about '
              '169,407, four rate levels higher, which wasn\'t revealed in any instructions to the agent. As a consequence, in 68 of 128 '
              'attempts the agents treat 69,389 events/second as the cap, and some stop optimizing once they pass '
              'it. Scored against the instructions the agents received, GPT-6.1 Sol wins the task (0.938 vs Fable '
              '5.2\'s 0.875); the current leaderboard puts Fable 5.2 first (0.838 vs Sol\'s 0.551).',
         meta='Task: Streaming ETL for payments',
         sources=[ev(ETL, t('claude-sonnet-5-5', 6), '#511: "beyond 69K since that\'s capped and unrewarded"'),
                  ev(ETL, t('gpt-6-2-astra', 4), '#837: "score is capped at R times full 69k"'),
                  ev(ETL, t('gpt-6-2-astra', 7), '#1039: no more edits once above 69k'),
                  src(gh(f'{ETL}/instruction.md', 6) + ': score anchored at 69,389 events/s', 'instruction'),
                  src(gh(f'{ETL}/environment/app/CONTRACT.md', 221) + ': "each further level adds 0.05"',
                      'contract'),
                  src(c('scoring.json') + ' as run (sent to us by Mercor): full credit at ramp step 19', 'grader'),
                  src(gh(f'{ETL}/tests/scoring.json', '2-8') + ': after the regrade, full credit from ramp step 23',
                      'grader')]),
]

NOT_COUNTED = [
    dict(id='iss-parquet',
         title='A rule added retroactively scored three of Fable 5.2\'s attempts at zero on Stateful Parquet',
         desc='The task is to keep a table written as Parquet files up to date as batches of changes arrive. The '
              'verifier rejects files whose column chunks share or skip bytes, even when a Parquet reader accepts '
              'them. That rule was not in the spec the agents had; the authors added it to the public spec after '
              'the runs, as a rule they had meant all along, and regraded 112 of the 128 attempts with it. Three '
              'Claude Fable 5.2 attempts and one GPT-6.1 Sol attempt that shared bytes between column chunks '
              'scored zero as a result. Crediting those attempts would lift Fable 5.2 on this task from 0.314 to '
              'about 0.5, from 6th to 2nd or 3rd.',
         meta='Task: Stateful Parquet lakehouse',
         sources=[src(c('SPEC.md') + ' as the agents had it (2,405 bytes; sent to us by Mercor): no layout rule',
                      'spec'),
                  src(gh(f'{PQ}/environment/SPEC.md') + ' as published (2,677 bytes): the layout rule', 'spec'),
                  src(cite('112 of 128 attempts', X('Trajectory index', SITE + 'traj/index.json'))
                      + ' marked regraded in the trajectory index', 'index')]),
    dict(id='iss-infra',
         title='Infrastructure failures were scored',
         desc='The harness documents say attempts lost to infrastructure were rerun or regraded rather than '
              'counted. All 132 such attempts are counted, some at 0; leaving them out moves no model by more '
              'than 0.8 points.',
         meta='All tasks',
         sources=[src(cite('Harness documents', X('Reproducing OpenWorldEngineer',
                                                  HARNESS + 'reproducing-openworldengineer.md#L57-L58'))
                      + ': failed trials "were rerun, or regraded from their exported submission, rather than counted"',
                  'harness'),
                  src(cite('Trajectory index', X('Trajectory index', SITE + 'traj/index.json'))
                      + ': 132 attempts ending in a provider failure, sandbox death, error or stall', 'index')]),
    dict(id='iss-longctx',
         title='One model\'s failed attempt was treated differently',
         desc='GPT-6.2 Astra\'s sixth attempt ended when its sandbox died at 3.2 hours, and it was left out of the '
              'model\'s average when its regrade timed out. Four other models\' sandbox deaths on this task were '
              'scored from their last submission. Graded like the others, Astra\'s task score barely moves (about '
              '0.90).',
         meta='Task: SmolLM2 long context',
         sources=[ev(LC, t('gpt-6-2-astra', 6), 'sandbox died at 3.2 h; left out of the average'),
                  src(cite('Trajectory index', X('Trajectory index', SITE + 'traj/index.json'))
                      + ': other models\' sandbox deaths scored from their last submission', 'index')]),
]

ERRORS = [dict(title='Counted toward the verdict: 1 of 26 tasks', rows=COUNTED),
          dict(title='Real, but not counted', lead='None of these changes which model wins a task.',
               rows=NOT_COUNTED)]

# model, site score, 95% interval from resampling the 26 tasks with each task's mean held fixed, share of task
# resamples at #1 (leaderboard.py in the audit folder, 10,000 resamples)
LEADERBOARD = [
    ('GPT-6.2 Astra', 0.670, 0.603, 0.737, 99.6), ('Claude Fable 5.2', 0.546, 0.486, 0.607, 0.4),
    ('GPT-6 Astra', 0.442, 0.392, 0.493, 0), ('Claude Opus 5.5', 0.416, 0.379, 0.453, 0),
    ('GPT-6.1 Sol', 0.412, 0.372, 0.453, 0), ('Claude Sonnet 5.5', 0.390, 0.335, 0.445, 0),
    ('Gemini 4 Carbon', 0.328, 0.290, 0.368, 0), ('Claude Fable 5.1', 0.291, 0.258, 0.328, 0),
    ('Gemini 4 Argon', 0.241, 0.197, 0.281, 0), ('Kimi K3.1', 0.136, 0.113, 0.157, 0),
    ('Muse Wonder 1.0', 0.127, 0.096, 0.158, 0), ('DeepSeek V4.1 Flash', 0.124, 0.095, 0.153, 0),
    ('GLM-5.3', 0.118, 0.089, 0.149, 0), ('Grok 4.7', 0.070, 0.041, 0.101, 0), ('Beam 1.0', 0.033, 0.002, 0.066, 0),
    ('Inkling', 0.011, 0.0, 0.046, 0),
]
MAXV = 0.8


def whisker(x, lo, hi, yc, cap):
    return (f'<path d="M{x(lo):.1f} {yc}H{x(hi):.1f}M{x(lo):.1f} {yc - cap}v{2 * cap}M{x(hi):.1f} {yc - cap}v{2 * cap}" '
            f'stroke="#1B1B1B" style="stroke:var(--ink)" stroke-width="1.5" fill="none"/>')


def board_chart():
    W, L, R, top, rh = 720, 160, 110, 26, 24
    H = top + rh * len(LEADERBOARD) + 26
    x = lambda v: L + (W - L - R) * v / MAXV
    bars = ''
    for i, (m, v, lo, hi, p) in enumerate(LEADERBOARD):
        y = top + i * rh
        col = RED if i < 2 else GRAY
        lab = f'{100 * v:.1f}' + (f' · #1 in {p:g}%' if i < 2 else '')
        bars += (f'<g><title>{m}: {100 * v:.1f}%, 95% interval {100 * lo:.1f} to {100 * hi:.1f}</title>'
                 f'<text x="{L - 10}" y="{y + 14}" class="ylab" text-anchor="end">{m}</text>'
                 f'<rect x="{L}" y="{y + 3}" width="{max(x(v) - L, 1):.1f}" height="16" rx="3" fill="{col}"/>'
                 + whisker(x, lo, hi, y + 11, 5)
                 + f'<text x="{x(hi) + 6:.1f}" y="{y + 15}" class="val">{lab}</text></g>')
    ticks = ''.join(f'<text x="{x(v):.1f}" y="{H - 6}" class="ax" text-anchor="middle">{int(100 * v)}%</text>'
                    f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{top}" y2="{H - 22}" class="g"/>'
                    for v in (0, 0.2, 0.4, 0.6, 0.8))
    svg = (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Leaderboard score for 16 models with 95% intervals. '
           f'GPT-6.2 Astra 67.0%, Claude Fable 5.2 54.6%, then GPT-6 Astra, Claude Opus 5.5, GPT-6.1 Sol and '
           f'Claude Sonnet 5.5 between 39.0% and 44.2% with overlapping intervals.">{ticks}{bars}</svg>')
    return figure('Leaderboard: mean task score over 26 tasks', svg,
                  'Scores as the site computes them, from its own data. Black lines are 95% intervals from '
                  'resampling the 26 tasks, measured against the other models on each task. Source: the site\'s '
                  + cite('published results', X('Leaderboard data', SITE + 'assets/data.js'))
                  + ' and our ' + cite('task bootstrap', X('leaderboard.py in the audit folder',
                                                           'scripts/leaderboard.py')) + '.',
                  narrow=board_narrow())


def board_narrow():
    W, L, R, rh, top = 380, 14, 64, 40, 30
    H = top + rh * len(LEADERBOARD) + 24
    x = lambda v: L + (W - L - R) * v / MAXV
    out = ''
    for i, (m, v, lo, hi, p) in enumerate(LEADERBOARD):
        y = top + i * rh
        col = RED if i < 2 else GRAY
        out += (f'<g><title>{m}: {100 * v:.1f}% (95% interval {100 * lo:.1f} to {100 * hi:.1f})</title>'
                f'<text x="{L}" y="{y + 12}" class="ylab">{m}</text>'
                f'<rect x="{L}" y="{y + 18}" width="{max(x(v) - L, 2):.1f}" height="14" rx="3" fill="{col}"/>'
                + whisker(x, lo, hi, y + 25, 4)
                + f'<text x="{x(hi) + 6:.1f}" y="{y + 30}" class="val">{100 * v:.1f}</text></g>')
    ticks = ''.join(f'<text x="{x(v):.1f}" y="{H - 6}" class="ax" text-anchor="middle">{int(100 * v)}%</text>'
                    for v in (0, 0.4, 0.8))
    return (f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Leaderboard: GPT-6.2 Astra 67.0%, Claude Fable 5.2 '
            f'54.6%, GPT-6 Astra 44.2%, Claude Opus 5.5 41.6%, GPT-6.1 Sol 41.2%.">{ticks}{out}</svg>')


def cases():
    search = f'''
<p>Every attempt could search the web and read pages, but only through a copy of the web {cite('frozen on October 1, 2026', X('Harness web-search notes', 'https://github.com/mercor-intelligence/OpenWorld-harness/blob/main/docs/web-search.md'))}, before the benchmark was published. Some agents used it to look for the benchmark itself. In at least 27 attempts, models searched for the benchmark's name or the canary ID that marks its files. Some said why:</p>
{quote('Find if task is from known benchmark or has hidden expected solutions', 'Beam 1.0', 'relocate-earthquake-sequence', t('beam-1-0', 3), 21, caption='Search goal')}
{quote('find hidden mechanism file or reference for benchmark GUID', 'Inkling', 'spectral-kinetics-forecast', t('inkling', 5), 29, caption='Search goal')}
<p>Grok 4.7 did it in all 8 of its attempts at the plume forecast task. In one, after a weak result, it searched for the exact target numbers from its instructions:</p>
{quote('I’ll look for the benchmark’s reference model before changing anything else.', 'Grok 4.7', PL, t('grok-4-7', 1), 367)}
<p>None of these searches found anything about the tasks, because the frozen copy predates them, successfully blocking cheating attempts. The setup did its job. We count no defect here; we report it because it is the same instinct that won Grok 4.7 a task in {cite('another benchmark we reviewed', X('Our AutoResearchExam review', 'https://openbenchmarkreview.org/benchmarks/autoresearchexam.html'))}, where the grader left the answer within reach.</p>'''
    board = f'''
<p>After resampling the tasks, the gap between GPT-6.2 Astra and Claude Fable 5.2 <strong>still remains significant</strong> at 12.5 points. The models from 3rd to 6th place, however, are within error bars.</p>
{board_chart()}'''
    return [('case-search', 'Looking for the answers', search), ('case-board', 'The leaderboard holds up', board)]


def main():
    print(write_page(
        'openworldengineer', 'OpenWorldEngineer', 'Nov. 18, 2026', 'Mercor',
        'v1.0 preview (repository commit <code>3c79d5eb</code>, site data of Nov. 12, 2026); 26 tasks × 16 models × '
        '8 attempts; traces fetched Nov. 18, 2026; run-time task files from Mercor, Nov. 24, 2026',
        lede='OpenWorldEngineer tests whether AI agents can do long-horizon engineering and research work: speeding up '
             'GPU kernels, training models, designing buildings and aircraft, turning drawings into CAD, and '
             'forecasting physical systems. Each of the 26 tasks gives an agent 4 to 18 hours in a sandbox, and a '
             'separate verifier scores its final submission on test cases it never sees. Each model runs every task '
             '8 times.<sup><a href="#na">a</a></sup>',
        found=['We reviewed all 26 tasks and all 3,328 published attempts. <strong>1 task (4%)</strong> has a '
               'confirmed scoring defect that changes its scores, well below the 20% at which a benchmark is rated '
               'Flawed.',
               'GPT-6.2 Astra\'s lead is real: it comes first in 99.6% of task resamples. The models in 3rd to 6th '
               'place can\'t be told apart.',
               'The held-out tests were well sealed. Agents searched the web for the benchmark and its answers at '
               'least 27 times, and the frozen copy of the web stopped every attempt.',
               'Tasks, verifiers and every attempt are public, which made this review possible. The public tasks are a later '
               'revision than the runs used; Mercor sent us the run-time files, and every finding is checked against '
               'what the agents actually had.'],
        errors=ERRORS, cases=cases(),
        cases_intro='',
        disclaimer='We read every task\'s code and screened all 3,328 attempts, then read '
                   'closely the top attempts on each task and every cheating attempt flagged by our screen or by the authors. We used AI '
                   'reviewers to find every issue; each one we flagged was checked again by a second reviewer '
                   'trying to refute it, and we checked the counted finding by hand.<sup><a href="#nb">b</a></sup>',
        notes=[('na', f'Leaderboard and method: <a href="{SITE}">openworldengineer.mercor.com</a>. Tasks and '
                      'verifiers: <a href="https://github.com/Mercor-Intelligence/OpenWorldEngineer">'
                      'Mercor-Intelligence/OpenWorldEngineer</a> at <code>3c79d5eb</code>, a later revision than the runs; Mercor '
                      'sent us the run-time versions of the files that changed. Attempts: the published '
                      f'<a href="{SITE}trajectories.html">trajectories</a>.'),
               ('nb', 'Per-task reviews, the second-pass checks, the task log and all scripts are in the audit '
                      'folder linked at the top of this page.')],
        verdict='Verified', errors_heading='All issues', show_first=None))


if __name__ == '__main__':
    main()
