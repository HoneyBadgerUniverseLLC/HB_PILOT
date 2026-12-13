"""Local, atomic recovery snapshots; never writes to the source file."""
import json
import os
from pathlib import Path
import tempfile

class Recovery:
    def __init__(self, path=None):
        self.path = Path(path) if path else Path.home()/'.hb-pilot'/'recovery.json'

    def load(self):
        if not self.path.exists():
            return None
        value = json.loads(self.path.read_text(encoding='utf-8'))
        if (not isinstance(value,dict) or not isinstance(value.get('source'),str)
                or value.get('mode') not in ('modern','1981','v42')
                or (value.get('path') is not None and not isinstance(value['path'],str))):
            raise ValueError('Invalid recovery snapshot')
        return value

    def store(self, source, mode, path=None):
        self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        fd, name = tempfile.mkstemp(dir=self.path.parent, prefix='.recovery-')
        try:
            with os.fdopen(fd,'w',encoding='utf-8') as f:
                json.dump({'source':source,'mode':mode,'path':str(path) if path else None},f)
                f.flush()
                os.fsync(f.fileno())
            os.replace(name,self.path)
        finally:
            Path(name).unlink(missing_ok=True)

    def clear(self):
        self.path.unlink(missing_ok=True)
