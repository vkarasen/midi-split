from mido import MidiFile

def print_midi_file_info(file_path: str) -> None:
    print(f"Reading MIDI file: {file_path}")

    mid = MidiFile(file_path)

    for i, track in enumerate(mid.tracks):
        print('Track {}: {}'.format(i, track.name))
        for msg in track:
            print(msg)

def main() -> None:
    print_midi_file_info('/mnt/c/Users/bishop/My Downloads/karma-police-radiohead.mid')
    print_midi_file_info('/mnt/c/Users/bishop/My Downloads/karma_police_upd.mid')
