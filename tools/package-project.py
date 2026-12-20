#!/usr/bin/env python3
"""Papyon'un kaynak ve rapor paketlerini yerel çalışma verisi olmadan üretir."""
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'output'
FOLDERS = ('src', 'database', 'scripts', 'tests', 'tools', 'docs', '.config')
EXCLUDED = {'.git', '.local', '.runtime', '.dotnet', '.tools', 'bin', 'obj',
            '__pycache__', 'node_modules', 'test-results', '.DS_Store'}
SUFFIXES = {'.cs', '.csproj', '.cshtml', '.css', '.js', '.json', '.sql',
            '.sh', '.py', '.md', '.html', '.pdf', '.png', '.jpg', '.svg',
            '.ico', '.map', '.txt', '.woff', '.woff2', '.ttf', '.sln', '.slnx',
            '.yaml', '.yml', '.http', '.xml', '.resx', '.config', '.cjs', '.mjs'}


def allowed(path):
    rel = path.relative_to(ROOT)
    return (path.is_file() and not path.is_symlink()
            and rel.parts[:2] != ('docs', 'design')
            and not any(part in EXCLUDED or part.startswith('bin\\') for part in rel.parts)
            and (path.suffix.lower() in SUFFIXES
                 or path.name.upper().startswith(('LICENSE', 'NOTICE', 'COPYING')))
            and not path.name.startswith(('.env', 'appsettings.Local'))
            and not (path.suffix.lower() in {'.json', '.txt'}
                     and any(word in path.name.lower() for word in ('cookie', 'secret', 'credential'))))


def main():
    required = [ROOT/'README.md', ROOT/'docs/PAPYON_REHBERI.pdf', ROOT/'docs/RAPOR.pdf',
                ROOT/'database/schema.sql', ROOT/'src/Papyon/Papyon.csproj']
    missing = [str(p.relative_to(ROOT)) for p in required if not p.is_file()]
    if missing:
        raise SystemExit('Paket için eksik dosyalar: ' + ', '.join(missing))
    OUTPUT.mkdir(exist_ok=True)
    source = OUTPUT/'Papyon-Kaynak.zip'
    files = set()
    for folder in FOLDERS:
        base = ROOT / folder
        if base.is_dir():
            files.update(p for p in base.rglob('*') if allowed(p))
    files.update(p for p in ROOT.iterdir() if allowed(p))
    for name in ('.gitignore', '.editorconfig', '.gitattributes'):
        if (ROOT/name).is_file():
            files.add(ROOT/name)
    with zipfile.ZipFile(source, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(files):
            archive.write(path, 'Papyon/' + path.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(OUTPUT/'Papyon-Rapor.zip', 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        archive.write(ROOT/'docs/RAPOR.pdf', 'RAPOR.pdf')
    with zipfile.ZipFile(source) as archive:
        assert archive.testzip() is None, 'ZIP doğrulaması başarısız.'
        assert all('/.local/' not in name and '/bin/' not in name and '/obj/' not in name
                   for name in archive.namelist()), 'Yerel çıktı pakete girdi.'
    print(f'{source} ({len(files)} dosya)')
    print(OUTPUT/'Papyon-Rapor.zip')


if __name__ == '__main__':
    main()
