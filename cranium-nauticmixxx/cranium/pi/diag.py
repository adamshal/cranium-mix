"""Read-only connection evidence captured on the Pi during an offline update."""
from pathlib import Path
import stat
import subprocess


def capture():
    devices=[]
    for entry in sorted(Path('/sys/bus/usb/devices').glob('*')):
        if not (entry/'idVendor').exists():
            continue
        fields={}
        for name in ('idVendor','idProduct','manufacturer','product'):
            try:
                fields[name]=(entry/name).read_text().strip()
            except OSError:
                pass
        if fields:
            devices.append(fields)
    evidence={'usb_devices':devices,'audio':{},'midi_nodes':[]}
    for name,path in [('cards','/proc/asound/cards'),('sequencer','/proc/asound/seq/clients')]:
        try:
            evidence['audio'][name]=Path(path).read_text()
        except OSError as error:
            evidence['audio'][name]=str(error)
    for node in sorted(Path('/dev/snd').glob('midi*')):
        value=node.stat()
        evidence['midi_nodes'].append({'name':node.name,'mode':stat.filemode(value.st_mode),'uid':value.st_uid,'gid':value.st_gid})
    # Bounded diagnostic copies before replacing the app. Never touch music USBs.
    evidence['previous_app']={}
    for name in ('startup-performance.json','performance.json','nauticmixxx.log','media.log'):
        path=Path('/home/pi/.local/state/cranium')/name
        try:
            if path.is_symlink():continue
            with path.open('rb') as stream:
                stream.seek(0,2);stream.seek(max(0,stream.tell()-262144))
                evidence['previous_app'][name]=stream.read(262144).decode('utf-8','replace')
        except OSError:pass
    for name,command in [('throttling',['vcgencmd','get_throttled']),
                         ('kernel',['dmesg','--level=err,warn']),
                         ('previous_boot_kernel',['journalctl','-k','-b','-1','--no-pager','-n','100'])]:
        try:
            result=subprocess.run(command,capture_output=True,text=True,timeout=3)
            evidence[name]={'code':result.returncode,'text':(result.stdout+result.stderr)[-24000:]}
        except (OSError,subprocess.TimeoutExpired):evidence[name]={'status':'unavailable'}
    return evidence
