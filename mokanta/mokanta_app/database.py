import os
from django.conf import settings


# Database
songList = []
reservedSongs = []

# Functions
def create_song_list():
    global songList   # tell Python to use the global variable

    base_dir = os.path.join(settings.MIDI_URL)
    files = []

    # Scan directory
    for filename in os.listdir(base_dir):
        if filename.lower().endswith((".mid", ".kar")):
            full_path = os.path.join(base_dir, filename)
            created_time = os.path.getctime(full_path)
            files.append((created_time, filename))

    # Sort by date created then filename
    files.sort(key=lambda x: (x[0], x[1]))

    # Build a list of (number, filename) tuples instead of a dict,
    # since dicts don't paginate/filter cleanly
    song_items = [
        (f"{idx:05d}", filename)
        for idx, (_, filename) in enumerate(files, start=1)
    ]

    songList = song_items
    # print(f"\ncreate_song_list: SongList : \n{songList}\n")

def get_song_list():
    return songList


def reserve_Song(songNumber, fileName, userName):
    """
    Example to Access:
        reservedSongs = [
            (13414, "songname", "username"),
            (13415, "another song", "juan")
        ]
        # Access
        print(reservedSongs[0])        # (13414, 'songname', 'username')
        print(reservedSongs[0][1])     # 'songname'

    """

    global reservedSongs
    # gumawa ng tuple (songNumber, fileName, userName)
    reservedSongs.append((songNumber, fileName, userName))
    print(f"**Reserved by: {userName} | {songNumber} : {fileName}")

    print(reservedSongs)


def get_reserved_songs():
    return reservedSongs        

def remove_finished_song():
    if not reservedSongs:
        return None
    removed = reservedSongs.pop(0)
    print("Removed:", removed)
    print("Remaining:", reservedSongs)
    return removed

def remove_all_reserved():
    reservedSongs.clear()
    print("Removed all resreved songs.")

def remove_specific_reserved_song(songN, userN):
    """
    remove specific tuple
        song[0] → songNumber
        song[1] → fileName
        song[2] → userName
    """
    reservedSongs = [
        song for song in reservedSongs
        if not (song[0] == songN and song[2] == userN)
    ]
    print(reservedSongs)