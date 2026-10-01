import 'lyric_line.dart';

class Playback {
  const Playback({required this.audioUri, required this.lyrics});

  final Uri audioUri;
  final List<LyricLine> lyrics;
}
