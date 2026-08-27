from pathlib import Path

STAGES = {
    'audit': 1,
    'cleaning': 2,
    'descriptive': 3,
    'statistical': 7,
    'machine_learning': 8,
    'visualizations': 9,
    'all': 10,
}


def run_stage(stage):
    if stage not in STAGES:
        raise ValueError(f'Unknown stage: {stage}')

    source_path = Path(__file__).with_name('run_analysis.py')
    source = source_path.read_text(encoding='utf-8')
    marker = '# -----------------------------\n# '
    chunks = source.split(marker)
    preamble = chunks[0]
    helpers = ''
    numbered = {}
    current_stage = None
    for chunk in chunks[1:]:
        number, body = chunk.split('\n', 1)
        prefix = number.split('.')[0].strip()
        if not prefix.isdigit():
            if prefix == 'Helpers':
                helpers = marker + number + '\n' + body
            elif current_stage is not None:
                numbered[current_stage] += marker + number + '\n' + body
            continue
        current_stage = int(prefix)
        numbered[current_stage] = marker + number + '\n' + body

    namespace = {'__name__': '__main__', '__file__': str(source_path)}
    exec(compile(preamble, str(source_path), 'exec'), namespace)
    exec(compile(helpers, str(source_path), 'exec'), namespace)
    for number in range(1, STAGES[stage] + 1):
        exec(compile(numbered[number], str(source_path), 'exec'), namespace)


if __name__ == '__main__':
    run_stage('all')
