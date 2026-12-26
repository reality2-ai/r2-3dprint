"""Pack the presentation viewer as a single HTML file, using the fitted CAD export verbatim."""
import argparse
import base64
import json
import shutil
import subprocess
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
SENSOR = HERE.parents[2]


def encoded(path):
    return base64.b64encode(path.read_bytes()).decode('ascii')


def build(target,viewer_only=False):
    esbuild = HERE.parent / 'node_modules/.bin/esbuild'
    bundle = subprocess.check_output([
        str(esbuild) if esbuild.exists() else shutil.which('esbuild') or 'esbuild',
        'showcase.js', '--bundle', '--minify', '--legal-comments=inline',
    ], cwd=HERE, text=True)
    # Keep the embedded shader source free of trailing whitespace in Git.
    bundle = '\n'.join(line.rstrip(' \t') for line in bundle.split('\n'))
    # Only the tree from the real brand artwork. The inlay itself is in the GLB.
    logo = ElementTree.parse(SENSOR.parent / 'mariko-sticker.svg').find('.//*[@id="tree"]')
    if viewer_only:
        # Keep the already-verified fitted meshes and all nine tilt poses verbatim.
        previous=target.read_text()
        assets=json.loads(previous.split('const assets=',1)[1].split(';</script>',1)[0])
    else:
        from solar import fitted_scenes
        assets = {p.stem: 'data:image/jpeg;base64,' + encoded(p)
                  for p in sorted((HERE / 'assets').glob('*.jpg'))}
        clipped, tilt = fitted_scenes()
        assets['model'] = base64.b64encode(clipped).decode('ascii')
        assets['tilt'] = base64.b64encode(tilt).decode('ascii')
    page = (HERE / 'index.html').read_text()
    page = page.replace('__PALETTE__', (HERE / 'palette.css').read_text())
    page = page.replace('__TREE__', logo.attrib['d']).replace('__DATA__', json.dumps(assets))
    license = Path(subprocess.check_output(
        ['node', '-p', 'require.resolve("three")'], cwd=HERE, text=True).strip()).parents[1] / 'LICENSE'
    page = page.replace('__SCRIPT__', '/*' + license.read_text() + '*/\n' + bundle.replace('</script', r'<\/script'))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, nargs='?',
                        default=SENSOR/'view/MarikoNode-73-bridge.html')
    parser.add_argument('--viewer-only',action='store_true',help='reuse embedded CAD and textures; rebuild presentation only')
    args=parser.parse_args()
    build(args.output,args.viewer_only)
