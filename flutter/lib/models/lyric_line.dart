class LyricSyllable {
  const LyricSyllable({
    required this.timeMs,
    required this.endMs,
    required this.text,
  });

  final int timeMs;
  final int endMs;
  final String text;
}

class LyricLine {
  const LyricLine(this.syllables);

  final List<LyricSyllable> syllables;

  int get startMs => syllables.first.timeMs;
  int get endMs => syllables.last.endMs;

  static List<LyricLine> fromEvents(List<dynamic> events) {
    final parsed = <({int timeMs, String text})>[];
    for (final event in events) {
      if (event is! Map<String, dynamic> ||
          event['time'] is! num ||
          event['text'] is! String) {
        throw const FormatException('Invalid lyric event returned by Django.');
      }
      final time = (event['time'] as num).round();
      var text = (event['text'] as String).replaceAll('\r', '\n');
      if (text.startsWith('/') || text.startsWith('\\')) {
        parsed.add((timeMs: -1, text: ''));
        text = text.substring(1);
      }
      final parts = text.split('\n');
      for (var i = 0; i < parts.length; i++) {
        if (i > 0) parsed.add((timeMs: -1, text: ''));
        if (parts[i].isNotEmpty) {
          parsed.add((timeMs: time, text: parts[i]));
        }
      }
    }

    final groups = <List<({int timeMs, String text})>>[];
    var current = <({int timeMs, String text})>[];
    for (final syllable in parsed) {
      if (syllable.timeMs < 0) {
        if (current.isNotEmpty) groups.add(current);
        current = [];
      } else {
        current.add(syllable);
      }
    }
    if (current.isNotEmpty) groups.add(current);

    final flattened = groups.expand((line) => line).toList(growable: false);
    var flatIndex = 0;
    return groups
        .map((line) {
          final syllables = line
              .map((syllable) {
                final end = flatIndex + 1 < flattened.length
                    ? flattened[flatIndex + 1].timeMs
                    : syllable.timeMs + 2000;
                flatIndex++;
                return LyricSyllable(
                  timeMs: syllable.timeMs,
                  endMs: end > syllable.timeMs ? end : syllable.timeMs + 1,
                  text: syllable.text,
                );
              })
              .toList(growable: false);
          return LyricLine(syllables);
        })
        .toList(growable: false);
  }
}
