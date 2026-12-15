"""Publish NEMA14 JST 0.1.9 to tscircuit as AnasSarkiz/nema14-jst.

Run from anywhere after `tsci login`:
    python3 studies/nema14-jst-two-pcb-holes/scripts/publish-tscircuit.py
The session token is read from TSCI_TOKEN, or from the tsci config file.
Add --dry-run to stage and check the files without uploading anything.
"""
import base64, gzip, json, os, pathlib, sys, urllib.error, urllib.parse, urllib.request

STUDY = pathlib.Path(__file__).resolve().parents[1]
REPO_ROOT = STUDY.parents[1]
API = 'https://registry-api.tscircuit.com/'
NAME = 'AnasSarkiz/nema14-jst'
VERSION = '0.1.9'
SOURCE = 'https://github.com/AnasSarkiz/NEMA14_RP2040/tree/fix/nema14-jst-usb-paste-and-via-in-pad/studies/nema14-jst-two-pcb-holes'

README = f"""# NEMA14 JST {VERSION} (prototype)

**Not yet hardware-tested.** Build a small first batch before a large order.

Changes from 0.1.8:
- DATA USB-C shell-tab solder paste moved 1.0 mm left, onto its four slots. In 0.1.8 every opening sat 1.0 mm right of its slot.
- The bottom DATA knockout label moved 1.0 mm left, so it is centred on its connector (x = 9.35). POWER was already centred.

Order notes:
- Five signal vias sit in pads (VM_SENSE, VREF, 3V3, STEP, USB D−). Order with the vias filled and capped.
- Use the regenerated Gerbers from the source link: they print the POWER and DATA letters, which the 0.1.8 Gerbers did not.

Checks: 71/71 nets connected, no copper closer than 0.15 mm. Copper is unchanged from 0.1.8.

[Source and fabrication files]({SOURCE})
"""

def token():
    if os.environ.get('TSCI_TOKEN'):
        return os.environ['TSCI_TOKEN']
    home = pathlib.Path.home()
    for p in [home/'.config/tscircuit-nodejs/config.json',
              home/'Library/Preferences/tscircuit-nodejs/config.json',
              pathlib.Path(os.environ.get('APPDATA', home))/'tscircuit-nodejs/Config/config.json']:
        if p.is_file():
            return json.loads(p.read_text())['sessionToken']
    sys.exit('No tscircuit session found. Run `tsci login` or set TSCI_TOKEN.')

def stage():
    circuit = (STUDY/'artifacts/checkpoint-routed.circuit.json').read_text()
    d = json.loads(circuit)
    paste = {e['pcb_solder_paste_id']: e['x'] for e in d if e['type'] == 'pcb_solder_paste' and 'x' in e}
    assert [round(paste[f'pcb_solder_paste_{i}'], 3) for i in (20, 22, 24, 26)] == [5.025, 5.025, 13.675, 13.675]
    label = next(e for e in d if e['type'] == 'pcb_silkscreen_text' and e['text'] == 'DATA')
    assert label['anchor_position']['x'] == 9.35
    package = {'name': '@tsci/AnasSarkiz.nema14-jst', 'version': VERSION, 'main': 'index.circuit.json',
               'license': 'ISC', 'repository': 'https://github.com/AnasSarkiz/NEMA14_RP2040',
               'description': 'NEMA14 JST: symmetric USB-C spacing, two PCB holes, in-stock AP63200 regulator. '
                              'Prototype, not yet hardware-tested.'}
    config = {'mainEntrypoint': 'index.circuit.json', 'includeBoardFiles': ['index.circuit.json'],
              'previewComponentPath': 'index.circuit.json'}
    return {'README.md': README, 'package.json': json.dumps(package, indent=2) + '\n',
            'tscircuit.config.json': json.dumps(config) + '\n',
            'index.circuit.json': circuit, 'dist/index/circuit.json': circuit}

def main():
    files = stage()
    print('Staged', NAME + '@' + VERSION, {k: len(v) for k, v in files.items()})
    if '--dry-run' in sys.argv:
        return
    tok = token()
    def post(endpoint, body):
        req = urllib.request.Request(API + endpoint, data=json.dumps(body).encode(),
                                     headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            sys.exit(f'Registry error {endpoint} {e.code}: {e.read(600).decode(errors="replace")}')
    version = NAME + '@' + VERSION
    try:
        with urllib.request.urlopen(API + 'package_releases/get?' + urllib.parse.urlencode(
                {'package_name_with_version': version}), timeout=30):
            sys.exit(f'{version} already exists; bump VERSION instead of overwriting it.')
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
    rid = post('package_releases/create', {'package_name_with_version': version})['package_release']['package_release_id']
    for path, text in files.items():
        archive = gzip.compress(json.dumps({'files': [{'file_path': path, 'content_text': text}]}).encode(), 9)
        post('package_files/upload_archive', {'package_release_id': rid,
                                              'archive_base64': base64.b64encode(archive).decode()})
        print('Uploaded', path)
    post('package_releases/update', {'package_release_id': rid, 'ready_to_build': True,
                                     'is_latest': True, 'license': 'ISC'})
    print('Published https://tscircuit.com/' + NAME)

if __name__ == '__main__':
    main()
