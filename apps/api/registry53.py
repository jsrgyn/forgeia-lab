"""Runtime registry. Standard library only: imported by the host runner and by the API.

Images are pinned by digest and must match the engine architecture. Absent runtimes stay blocked.
Nothing is downloaded: an image that is not already present is reported as not installed.
"""
ARCH='arm64'
PYTHON='sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016'
NODE='sha256:2dcba0c1231f6aeb65339ab6c76a46f4c1e5f697de5a48243abdcbf50edbc498'
POSTGRES='sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67'
LIMITS=dict(cpus='0.5',memory='256m',pids=64,disk='16m',seconds=8,output=4096)
PG='initdb -D /tmp/pg -A trust -U lab >/dev/null && pg_ctl -D /tmp/pg -o "-c listen_addresses= -k /tmp" -w -s start >/dev/null && '
RUNTIMES={
    'Python':dict(image=PYTHON,reference='python:3.12-slim',version=['python','-V'],lock='requirements.lock',
        commands=dict(lint='python -m py_compile {file}',test='python -m unittest -q',run='python {file}'),
        examples=dict(valid='ok.py',invalid='bad.py'),error='SyntaxError',license='PSF-2.0',source='https://www.python.org/downloads/'),
    'JavaScript':dict(image=NODE,reference='node:22-alpine',version=['node','-v'],lock='package-lock.json',
        commands=dict(lint='node --check {file}',test='node --test',run='node {file}'),
        examples=dict(valid='ok.mjs',invalid='bad.mjs'),error='SyntaxError',license='MIT',source='https://nodejs.org/en/about/previous-releases'),
    'TypeScript':dict(image=NODE,reference='node:22-alpine (remoção de tipos)',version=['node','-v'],lock='package-lock.json',
        commands=dict(run='node {file}'),examples=dict(valid='ok.ts',invalid='bad.ts'),error='SyntaxError|ERR_INVALID_TYPESCRIPT_SYNTAX',license='MIT',
        source='https://nodejs.org/api/typescript.html',
        note='Executa removendo anotações. Sem verificação de tipos: tsc não instalado.'),
    'SQL PostgreSQL':dict(image=POSTGRES,reference='postgres:17-alpine',version=['postgres','--version'],lock='',
        commands=dict(run=PG+'psql -X -q -v ON_ERROR_STOP=1 -h /tmp -U lab -d postgres -f {file}'),
        examples=dict(valid='ok.pg.sql',invalid='bad.pg.sql'),disk='192m',error='syntax error',license='PostgreSQL',source='https://www.postgresql.org/docs/17/'),
    'SQL SQLite':dict(image=PYTHON,reference='python:3.12-slim (sqlite3)',version=['python','-c','import sqlite3;print("SQLite",sqlite3.sqlite_version)'],lock='',
        commands=dict(run='python -c "import sqlite3,sys;sqlite3.connect(\':memory:\').executescript(open(sys.argv[1]).read());print(\'ok\')" {file}'),
        examples=dict(valid='ok.lite.sql',invalid='bad.lite.sql'),error='syntax error',license='Domínio público',source='https://www.sqlite.org/lang.html'),
    'Java':dict(image=None,reference='eclipse-temurin:21-jdk',version=[],lock='',commands=dict(build='javac {file}',run='java Ok'),
        examples=dict(valid='Ok.java',invalid='Bad.java'),license='GPL-2.0 com Classpath Exception',source='https://adoptium.net/'),
    'C':dict(image=None,reference='gcc:14',version=[],lock='',commands=dict(build='gcc -Wall -Werror -o /tmp/ok {file}',run='/tmp/ok'),
        examples=dict(valid='ok.c',invalid='bad.c'),license='GPL-3.0 com exceção de runtime',source='https://gcc.gnu.org/'),
    'C++':dict(image=None,reference='gcc:14 (g++) ou Clang 18',version=[],lock='',commands=dict(build='g++ -Wall -Werror -o /tmp/ok {file}',run='/tmp/ok'),
        examples=dict(valid='ok.cpp',invalid='bad.cpp'),license='GPL-3.0 com exceção ou Apache-2.0 com LLVM',source='https://clang.llvm.org/'),
    'Pascal':dict(image=None,reference='Free Pascal 3.2.2',version=[],lock='',commands=dict(build='fpc -o/tmp/ok {file}',run='/tmp/ok'),
        examples=dict(valid='ok.pas',invalid='bad.pas'),license='GPL-2.0 (compilador) e LGPL modificada (RTL)',source='https://www.freepascal.org/',
        note='Free Pascal compila Pascal e parte do dialeto Delphi ({$mode delphi}). Projetos Delphi com VCL, FireMonkey ou componentes comerciais exigem Embarcadero Delphi e não são suportados.'),
    'R':dict(image=None,reference='r-base 4.4',version=[],lock='',commands=dict(run='Rscript {file}'),
        examples=dict(valid='ok.R',invalid='bad.R'),license='GPL-2.0 ou GPL-3.0',source='https://cran.r-project.org/')}
FORMATS={
    'XML':dict(valid='ok.xml',invalid='bad.xml',rule='Sem DTD ou entidades externas'),
    'TXT':dict(valid='ok.txt',invalid='bad.txt',rule='Codificação declarada e decodificação estrita',encoding='utf-8'),
    'CSV':dict(valid='ok.csv',invalid='bad.csv',rule='Exportação neutraliza células iniciadas por = + - @ tabulação ou retorno'),
    'JSON':dict(valid='ok.json',invalid='bad.json',rule='Estrito, sem NaN, Infinity ou chaves duplicadas'),
    'YAML':dict(valid='ok.yaml',invalid='bad.yaml',rule='Subconjunto seguro: mapas, listas e escalares. Sem tags, âncoras, aliases ou múltiplos documentos'),
    'SQL':dict(valid='ok.pg.sql',invalid='bad.pg.sql',rule='Executado por dialeto em banco descartável (PostgreSQL e SQLite)')}
APPROVED={name:sorted(r['commands']) for name,r in RUNTIMES.items()}
