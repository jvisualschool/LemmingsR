"""Create the bilingual Logic AAF from the printed eleven-track session (pyaaf2)."""
import argparse
from pathlib import Path
import shutil
import tempfile

import aaf2


INSTRUMENTS = {
    "Clarinet": "클라리넷", "Flute": "플루트", "Accordion": "아코디언",
    "Marimba": "마림바", "Upright Bass": "콘트라베이스", "Tambourine": "탬버린",
    "Polka Kit": "폴카 드럼", "Pizzicato Strings": "피치카토 현악기",
    "Bassoon": "바순", "French Horn": "프렌치호른", "Glockenspiel": "글로켄슈필",
}


def name_session(source, destination):
    if source.resolve() == destination.resolve():
        raise ValueError("Choose a separate output file")
    with tempfile.TemporaryDirectory(dir=destination.parent) as folder:
        work = Path(folder) / destination.name
        shutil.copyfile(source, work)
        with aaf2.open(str(work), "rw") as session:
            composition, = session.content.toplevel()
            if len(composition.slots) != len(INSTRUMENTS):
                raise ValueError("Expected the eleven-track Polka session")
            for slot in composition.slots:
                original = slot.name
                _, instrument = original.split(" ", 1)
                name = f"{original} ({INSTRUMENTS[instrument]})"
                master = slot.segment.components[0].mob
                slot.name = master.name = name
        work.replace(destination)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("destination", type=Path)
    args = cli.parse_args()
    name_session(args.source, args.destination)
