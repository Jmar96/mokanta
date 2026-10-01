class Song {
  const Song({required this.number, required this.filename});

  final String number;
  final String filename;

  String get title =>
      filename.replaceFirst(RegExp(r'\.(mid|kar)$', caseSensitive: false), '');
}
