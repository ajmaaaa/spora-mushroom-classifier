"""Package the user-supplied HTML viewers and offline Indonesian audio."""
import argparse
from html import escape
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1] / 'shared'
CDN = 'https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js'
COMPACT_TEST = "document.documentElement.hasAttribute('data-spora-compact')"
DECORATION = re.compile(r'(\bconst (strawInst|grass|clods|pebbles|twigs|chips|leaves|eLeaves|blades|mossInst) = new THREE\.InstancedMesh\([^;\n]+\);)')
ANIMATION = re.compile(r'(requestAnimationFrame\(animate\);)')
CAMERA = re.compile(r'const camera = new THREE\.PerspectiveCamera\(\s*42,\s*container\.clientWidth / container\.clientHeight,\s*0\.1,\s*100\s*\);')
FIT_CAMERA = """
         if (document.documentElement.hasAttribute('data-spora-compact')) {
           const fitCamera = () => {
             const aspect = Math.max(0.15, container.clientWidth / Math.max(1, container.clientHeight));
             camera.aspect = aspect;
              camera.fov = THREE.MathUtils.radToDeg(2 * Math.atan(Math.tan(THREE.MathUtils.degToRad(21)) * Math.max(1, 1.22 / aspect)));
             camera.updateProjectionMatrix();
           };
           fitCamera();
           window.addEventListener('resize', fitCamera, {passive:true});
         }"""
FIRST_FRAME = """renderer.render(scene, camera);
          if (!container.dataset.rendered) {
            container.dataset.rendered = 'true';
            document.dispatchEvent(new Event('spora:rendered'));
            if (parent !== window) parent.postMessage('spora-preview-visible', '*');
          }"""
VIEWER_SETUP = """<script>
if (new URLSearchParams(location.search).has('compact')) document.documentElement.setAttribute('data-spora-compact', '');
(() => {
  const compact = document.documentElement.hasAttribute('data-spora-compact');
  const frameInterval = compact ? 1000 / 30 : 0;
  let wakeUntil = 0, nextFrame = 0, spin;
  window.sporaPixelRatio = (width, height) =>
    Math.min(window.devicePixelRatio || 1, 1.75, Math.max(1, Math.sqrt(640000 / Math.max(1, width * height))));
  const wake = () => { wakeUntil = performance.now() + 1250; };
  for (const event of ['pointerdown','pointerup','pointercancel','wheel','click','resize']) {
    window.addEventListener(event, wake, {passive:true});
  }
  window.addEventListener('pointermove', event => {
    if (event.buttons || event.pointerType === 'touch') wake();
  }, {passive:true});
  window.sporaShouldRender = () => {
    spin ??= document.querySelector('#btn-autorotate');
    const now = performance.now();
    if (now + 1 < nextFrame || (now > wakeUntil && spin.getAttribute('aria-pressed') !== 'true')) return false;
    nextFrame = now > nextFrame + frameInterval ? now + frameInterval : nextFrame + frameInterval;
    return true;
  };
})();
</script>"""


def viewer_shell():
    app = ROOT / 'app'
    css = (app / 'viewer-ui.css').read_text()
    icons = (app / 'icons.js').read_text().replace('export const ', 'const ')
    controls = (app / 'viewer-ui.js').read_text().split('\n', 1)[1]
    return f"""<style>{css}</style>
{VIEWER_SETUP}
<script type="module">{icons}\n{controls}</script>"""


def _package_viewer(source, item, shell):
    target = ROOT / item['model']
    text = (source / target.name).read_text()
    if text.count(CDN) != 1:
        raise ValueError(f'Unexpected viewer dependency: {target.name}')
    text = text.replace(CDN, '../vendor/three.min.js')
    text = re.sub(r'^\s*<link\b[^\n>]*(?:fonts\.googleapis\.com|fonts\.gstatic\.com)[^\n>]*>\n', '\n', text, flags=re.M)
    text = re.sub(r'<title>[^<]*</title>', lambda _: f'<title>{escape(item["scientific"])} | Spora 3D</title>', text, count=1)
    text = text.replace('</head>', shell + '</head>', 1)
    text = text.replace('renderer.shadowMap.enabled = true;', f'renderer.shadowMap.enabled = !{COMPACT_TEST};')
    text = re.sub(r'(renderer\.setPixelRatio\()([^;\n]+)(\);)',
                  lambda m: f'{m[1]}{COMPACT_TEST} ? window.sporaPixelRatio(container.clientWidth, container.clientHeight) : {m[2]}{m[3]}', text)
    text = DECORATION.sub(lambda m: f'{m[1]} if ({COMPACT_TEST}) {m[2]}.count = Math.ceil({m[2]}.count / 2);', text)
    text = re.sub(r'(scene\.background\s*=\s*new THREE\.Color\()[^)]+(\))', r'\g<1>0x101114\g<2>', text)
    text = re.sub(r'(scene\.background\.setHex\()[^)]+(\))', r'\g<1>0x101114\g<2>', text)
    if text.count('renderer.render(scene, camera);') != 1:
        raise ValueError(f'Unexpected render loop: {target.name}')
    text = text.replace('renderer.render(scene, camera);', FIRST_FRAME, 1)
    text, loops = ANIMATION.subn(lambda m: f'{m[1]}\n          if (document.hidden || (container.dataset.rendered && !window.sporaShouldRender())) return;', text)
    if loops != 1:
        raise ValueError(f'Unexpected animation schedule: {target.name}')
    text, cameras = CAMERA.subn(lambda match: match[0] + FIT_CAMERA, text)
    if cameras != 1:
        raise ValueError(f'Unexpected main camera: {target.name}')
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('source', type=Path)
    p.add_argument('--espeak', default='espeak-ng')
    p.add_argument('--espeak-data', type=Path)
    p.add_argument('--models-only', action='store_true')
    args = p.parse_args()
    catalog = json.loads((ROOT / 'catalog.json').read_text())
    pairs = catalog['pairs']
    singles = catalog['singles']
    shell = viewer_shell()
    for item in [*(pair[side] for pair in pairs for side in ('left', 'right')), *singles]:
        _package_viewer(args.source, item, shell)
    print(f'{len(pairs)} pasangan, {len(singles)} model tunggal, {2 * len(pairs) + len(singles)} model HTML.')
    if args.models_only:
        return
    with TemporaryDirectory() as tmp:
        wav = Path(tmp) / 'voice.wav'
        for pair in pairs:
            out = ROOT / pair['audio']; out.parent.mkdir(parents=True,exist_ok=True)
            cmd = [args.espeak, '-v','id','-s','150','-w',str(wav)]
            if args.espeak_data:
                cmd.append(f'--path={args.espeak_data}')
            subprocess.run([*cmd,'--stdin'],input=pair['narration'],text=True,check=True)
            subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',wav,'-codec:a','libmp3lame','-b:a','48k',out],check=True)
    print(f'{len(pairs)} narasi perbandingan.')


if __name__ == '__main__':
    main()
