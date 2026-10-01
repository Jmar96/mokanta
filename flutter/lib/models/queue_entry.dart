class QueueEntry {
  const QueueEntry({
    required this.number,
    required this.filename,
    required this.user,
  });

  final String number;
  final String filename;
  final String user;

  String get title =>
      filename.replaceFirst(RegExp(r'\.(mid|kar)$', caseSensitive: false), '');

  factory QueueEntry.fromJson(Map<String, dynamic> json) {
    final number = json['number'];
    final filename = json['filename'];
    final user = json['user'];
    if (number == null || filename is! String || user is! String) {
      throw const FormatException('Invalid queue item returned by Django.');
    }
    return QueueEntry(
      number: number.toString(),
      filename: filename,
      user: user,
    );
  }
}
