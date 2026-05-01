from mido import MidiFile, MidiTrack, MetaMessage
import argparse
import sys
import os

def transform_midi_to_single_track(input_path: str, output_path: str) -> None:
    """Transform a multi-track MIDI file to a single-track with channel assignments."""
    mid = MidiFile(input_path)

    # Create new MIDI file with Type 0 (single track)
    new_mid = MidiFile(type=0)
    new_track = MidiTrack()

    # First, add metadata from track 0 (if exists)
    # Track if we've already added a set_tempo message to avoid duplicates
    tempo_added = False

    if len(mid.tracks) > 0:
        for msg in mid.tracks[0]:
            if msg.type in ['time_signature', 'key_signature', 'track_name', 'text', 'copyright', 'sequence_number', 'marker', 'cue_marker', 'device_name', 'program_name', 'channel_prefix', 'midi_port', 'end_of_track']:
                new_track.append(msg.copy())
            elif msg.type == 'set_tempo' and not tempo_added:
                # Only add the first set_tempo message to avoid timing issues
                new_track.append(msg.copy())
                tempo_added = True

    # Collect all messages from musical tracks with timing
    all_messages = []

    # Process track 1 (right hand) - assign to channel 0
    if len(mid.tracks) > 1:
        current_time = 0
        for msg in mid.tracks[1]:
            current_time += msg.time
            if msg.type in ['note_on', 'note_off', 'program_change', 'control_change', 'pitchwheel']:
                new_msg = msg.copy(channel=0)
                all_messages.append((current_time, new_msg))

    # Process track 2 (left hand) - assign to channel 1
    if len(mid.tracks) > 2:
        current_time = 0
        for msg in mid.tracks[2]:
            current_time += msg.time
            if msg.type in ['note_on', 'note_off', 'program_change', 'control_change', 'pitchwheel']:
                new_msg = msg.copy(channel=1)
                all_messages.append((current_time, new_msg))

    # Sort messages by absolute time
    all_messages.sort(key=lambda x: x[0])

    # Convert back to relative timing and add to track
    prev_time = 0
    for abs_time, msg in all_messages:
        msg.time = abs_time - prev_time
        new_track.append(msg)
        prev_time = abs_time

    # Add end of track message
    new_track.append(MetaMessage('end_of_track', time=0))

    # Add the track to the new MIDI file
    new_mid.tracks.append(new_track)

    # Save the new file
    new_mid.save(output_path)
    print(f"Transformed MIDI saved to: {output_path}")

def print_midi_file_info(file_path: str) -> None:
    print(f"Reading MIDI file: {file_path}")

    mid = MidiFile(file_path)

    for i, track in enumerate(mid.tracks):
        print('Track {}: {}'.format(i, track.name))
        for msg in track:
            print(msg)

def main() -> None:
    """Main entry point with command-line argument parsing."""
    parser = argparse.ArgumentParser(
        description="Transform a multi-track MIDI file to a single-track with channel assignments."
    )
    parser.add_argument(
        "input_file",
        help="Path to the input MIDI file"
    )
    parser.add_argument(
        "output_file",
        nargs="?",
        help="Path to the output MIDI file (optional, defaults to input_file with '_single_track' suffix)"
    )
    parser.add_argument(
        "--info",
        action="store_true",
        help="Print detailed MIDI file information before and after transformation"
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress output except errors"
    )

    args = parser.parse_args()

    # Validate input file exists
    if not os.path.exists(args.input_file):
        print(f"Error: Input file '{args.input_file}' not found.", file=sys.stderr)
        sys.exit(1)

    # Generate output filename if not provided
    if args.output_file is None:
        base_name, ext = os.path.splitext(args.input_file)
        args.output_file = f"{base_name}_single_track{ext}"

    try:
        if args.info and not args.quiet:
            print("Original MIDI file info:")
            print_midi_file_info(args.input_file)
            print("\n" + "="*50)

        if not args.quiet:
            print("Transforming to single track...")

        transform_midi_to_single_track(args.input_file, args.output_file)

        if args.info and not args.quiet:
            print("\n" + "="*50)
            print("Transformed MIDI file info:")
            print_midi_file_info(args.output_file)

    except Exception as e:
        print(f"Error processing MIDI file: {e}", file=sys.stderr)
        sys.exit(1)
