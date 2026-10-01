import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:html/parser.dart' as html_parser;
import 'package:http/http.dart' as http;

import '../models/lyric_line.dart';
import '../models/playback.dart';
import '../models/queue_entry.dart';
import '../models/song.dart';

class KaraokeApiException implements Exception {
  const KaraokeApiException(this.message);

  final String message;

  @override
  String toString() => message;
}

class KaraokeApi {
  KaraokeApi({Uri? baseUri, http.Client? client})
    : baseUri = baseUri ?? _defaultBaseUri,
      _client = client ?? http.Client();

  static const _configuredBaseUrl = String.fromEnvironment(
    'MOKANTA_API_BASE_URL',
    defaultValue: 'http://10.0.2.2:8000',
  );

  static Uri get _defaultBaseUri {
    final uri = Uri.tryParse(_configuredBaseUrl);
    if (uri == null ||
        !uri.hasAuthority ||
        (uri.scheme != 'http' && uri.scheme != 'https')) {
      throw FormatException(
        'MOKANTA_API_BASE_URL must be an absolute HTTP or HTTPS URL: '
        '$_configuredBaseUrl',
      );
    }
    return uri;
  }

  final Uri baseUri;
  final http.Client _client;
  String? _csrfToken;
  final Map<String, String> _cookies = {};

  Uri _uri(String path) => baseUri.resolve(path);

  Future<List<QueueEntry>> fetchQueue() async {
    final response = await _send(
      'GET',
      _uri('/api/reserved/'),
      headers: {'Accept': 'application/json'},
    );
    final body = _decodeResponse(response);
    final queue = body['queue'];
    if (queue is! List) {
      throw const KaraokeApiException('Django returned an invalid queue.');
    }
    return queue
        .map((item) {
          if (item is! Map<String, dynamic>) {
            throw const KaraokeApiException(
              'Django returned an invalid queue item.',
            );
          }
          return QueueEntry.fromJson(item);
        })
        .toList(growable: false);
  }

  Future<List<Song>> fetchCatalog() async {
    const pageSize = 50;
    final songs = <Song>[];
    var page = 1;
    var pageCount = 1;

    do {
      final response = await _send(
        'GET',
        _uri('/mokanta_app/songlist/?page=$page'),
        headers: {'Accept': 'text/html'},
      );
      if (response.statusCode < 200 || response.statusCode >= 300) {
        throw KaraokeApiException(
          'Could not load Django song list (HTTP ${response.statusCode}).',
        );
      }

      final document = html_parser.parse(utf8.decode(response.bodyBytes));
      final pageInfo = document.querySelector('.result_info')?.text ?? '';
      if (document.querySelector('form input[name="password"]') != null) {
        throw const KaraokeApiException(
          'Sign in with your Django account to load the song catalog.',
        );
      }
      final pageMatch = RegExp(r'Page\s+\d+\s+of\s+(\d+)').firstMatch(pageInfo);
      if (pageMatch == null) {
        throw const KaraokeApiException(
          'Django song-list page did not include pagination details. '
          'Check that the server is running and the song-list page is public.',
        );
      }
      pageCount = int.parse(pageMatch.group(1)!);

      final rows = document.querySelectorAll('tbody tr');
      for (final row in rows) {
        final cells = row.querySelectorAll('td');
        if (cells.length < 3) continue;
        final number = cells[0].text.trim();
        final reserveButton = row.querySelector('button[onclick]');
        final call = reserveButton?.attributes['onclick'];
        if (number.isEmpty || call == null) continue;
        final arguments = _reservationArguments(call);
        songs.add(Song(number: number, filename: arguments.$2));
      }
      if (page < pageCount && rows.length < pageSize) {
        throw KaraokeApiException(
          'Django song list page $page returned ${rows.length} entries; '
          'expected $pageSize while loading page $pageCount.',
        );
      }
      page++;
    } while (page <= pageCount);

    return songs;
  }

  (String, String) _reservationArguments(String call) {
    final match = RegExp(
      r"""reserveSong\(\s*'((?:\\.|[^'])*)'\s*,\s*'((?:\\.|[^'])*)'""",
    ).firstMatch(call);
    if (match == null) {
      throw const KaraokeApiException(
        'Django song-list row did not contain a readable reservation action.',
      );
    }
    return (
      _decodeJavaScriptString(match.group(1)!),
      _decodeJavaScriptString(match.group(2)!),
    );
  }

  String _decodeJavaScriptString(String value) {
    return value.replaceAllMapped(
      RegExp(r'\\u([0-9a-fA-F]{4})'),
      (match) => String.fromCharCode(int.parse(match.group(1)!, radix: 16)),
    );
  }

  Future<void> login(String username, String password) async {
    if (username.trim().isEmpty || password.isEmpty) {
      throw const KaraokeApiException(
        'Enter your Django username and password.',
      );
    }
    await _ensureCsrfToken();
    final response = await _send(
      'POST',
      _uri('/mokanta_app/login/'),
      headers: {
        'Accept': 'text/html',
        'Content-Type': 'application/x-www-form-urlencoded',
        'Referer': _uri('/mokanta_app/login/').toString(),
        'X-CSRFToken': _csrfToken!,
      },
      body: Uri(
        queryParameters: {
          'csrfmiddlewaretoken': _csrfToken!,
          'username': username.trim(),
          'password': password,
          'next': '/mokanta_app/songlist/',
        },
      ).query,
    );
    final document = html_parser.parse(utf8.decode(response.bodyBytes));
    if (response.statusCode < 200 ||
        response.statusCode >= 300 ||
        document.querySelector('.result_info') == null) {
      throw const KaraokeApiException(
        'Django sign-in failed. Check your username and password.',
      );
    }
    final refreshedToken = document
        .querySelector('input[name="csrfmiddlewaretoken"]')
        ?.attributes['value'];
    if (refreshedToken != null && refreshedToken.isNotEmpty) {
      _csrfToken = refreshedToken;
    }
  }

  Future<void> register({
    required String username,
    required String email,
    required String password,
    required String passwordConfirmation,
  }) async {
    final cleanUsername = username.trim();
    final cleanEmail = email.trim();
    if (cleanUsername.isEmpty || cleanEmail.isEmpty || password.isEmpty) {
      throw const KaraokeApiException('Complete all account fields.');
    }
    if (password != passwordConfirmation) {
      throw const KaraokeApiException('The passwords do not match.');
    }

    final registerUri = _uri('/mokanta_app/register/');
    final form = await _send(
      'GET',
      registerUri,
      headers: {'Accept': 'text/html'},
    );
    if (form.statusCode < 200 || form.statusCode >= 300) {
      throw KaraokeApiException(
        'Could not open Django registration (HTTP ${form.statusCode}).',
      );
    }
    final formDocument = html_parser.parse(utf8.decode(form.bodyBytes));
    final csrfToken = formDocument
        .querySelector('input[name="csrfmiddlewaretoken"]')
        ?.attributes['value'];
    if (csrfToken == null || csrfToken.isEmpty) {
      throw const KaraokeApiException(
        'Django registration form did not include a CSRF token.',
      );
    }
    _csrfToken = csrfToken;

    final response = await _send(
      'POST',
      registerUri,
      headers: {
        'Accept': 'text/html',
        'Content-Type': 'application/x-www-form-urlencoded',
        'Referer': registerUri.toString(),
        'X-CSRFToken': csrfToken,
      },
      body: Uri(
        queryParameters: {
          'csrfmiddlewaretoken': csrfToken,
          'username': cleanUsername,
          'email': cleanEmail,
          'password1': password,
          'password2': passwordConfirmation,
        },
      ).query,
    );
    final document = html_parser.parse(utf8.decode(response.bodyBytes));
    final errors = document
        .querySelectorAll('.errorlist')
        .map((item) => item.text.trim())
        .where((text) => text.isNotEmpty)
        .toSet()
        .join('\n');
    final created =
        response.statusCode >= 200 &&
        response.statusCode < 300 &&
        document.querySelector('.msg-success') != null;
    if (!created) {
      throw KaraokeApiException(
        errors.isNotEmpty ? errors : 'Django could not create the account. Check the details and try again.',
      );
    }
    final loginToken = document
        .querySelector('input[name="csrfmiddlewaretoken"]')
        ?.attributes['value'];
    if (loginToken != null && loginToken.isNotEmpty) {
      _csrfToken = loginToken;
    }
    await login(cleanUsername, password);
  }

  Future<void> reserveSong(Song song, String userName) async {
    final path = [
      'api',
      'reserve_song',
      song.number,
      song.filename,
      userName,
    ].map(Uri.encodeComponent).join('/');
    final response = await _send(
      'GET',
      _uri('/$path/'),
      headers: {'Accept': 'application/json'},
    );
    final body = _decodeResponse(response);
    if (body['status'] != 'success') {
      throw KaraokeApiException(
        body['message']?.toString() ?? 'Django could not reserve this song.',
      );
    }
  }

  Future<List<QueueEntry>> finishSong() async {
    await _ensureCsrfToken();
    final headers = <String, String>{
      'Accept': 'application/json',
      'X-CSRFToken': _csrfToken!,
    };
    final response = await _send(
      'POST',
      _uri('/api/finish_song/'),
      headers: headers,
    );
    final body = _decodeResponse(response);
    final queue = body['queue'];
    if (queue is! List) {
      throw const KaraokeApiException('Django returned an invalid queue.');
    }
    return queue
        .map((item) {
          if (item is! Map<String, dynamic>) {
            throw const KaraokeApiException(
              'Django returned an invalid queue item.',
            );
          }
          return QueueEntry.fromJson(item);
        })
        .toList(growable: false);
  }

  Future<Playback> playSong(String filename) async {
    final response = await _send(
      'GET',
      _uri('/api/play/${Uri.encodeComponent(filename)}/'),
      headers: {'Accept': 'application/json'},
    );
    final body = _decodeResponse(response);
    final audio = body['audio'];
    if (audio is! String || audio.isEmpty) {
      throw const KaraokeApiException('Django did not return an audio URL.');
    }
    final audioUri = baseUri.resolve(audio);
    final rawLyrics = body['lyrics'];
    if (rawLyrics != null && rawLyrics is! List) {
      throw const KaraokeApiException('Django returned invalid lyric data.');
    }
    final lyrics = rawLyrics == null
        ? const <LyricLine>[]
        : LyricLine.fromEvents(rawLyrics as List<dynamic>);
    return Playback(audioUri: audioUri, lyrics: lyrics);
  }

  Future<void> _ensureCsrfToken() async {
    if (_csrfToken != null) return;
    final uri = _uri('/mokanta_app/login/');
    final response = await _send('GET', uri, headers: {'Accept': 'text/html'});
    if (response.statusCode < 200 || response.statusCode >= 300) {
      throw KaraokeApiException(
        'Could not get the Django CSRF token (HTTP ${response.statusCode}).',
      );
    }
    final html = utf8.decode(response.bodyBytes);
    final tokenMatch = RegExp(
      r'''name=["']csrfmiddlewaretoken["'][^>]*value=["']([^"']+)["']''',
    ).firstMatch(html);
    if (tokenMatch == null) {
      throw const KaraokeApiException(
        'Django login page did not include a CSRF token.',
      );
    }
    _csrfToken = tokenMatch.group(1)!;
  }

  Future<http.Response> _send(
    String method,
    Uri uri, {
    required Map<String, String> headers,
    String? body,
  }) async {
    var currentMethod = method;
    var currentUri = uri;
    var currentBody = body;
    var currentHeaders = Map<String, String>.from(headers);

    for (var redirects = 0; redirects <= 5; redirects++) {
      if (!kIsWeb && _cookies.isNotEmpty) {
        currentHeaders['Cookie'] = _cookies.entries
            .map((entry) => '${entry.key}=${entry.value}')
            .join('; ');
      }
      final request = http.Request(currentMethod, currentUri)
        ..followRedirects = false
        ..headers.addAll(currentHeaders);
      if (currentBody != null) request.body = currentBody;
      final streamed = await _client.send(request);
      final response = await http.Response.fromStream(streamed);
      _storeCookies(response);

      final location = response.headers['location'];
      final isRedirect = const [
        301,
        302,
        303,
        307,
        308,
      ].contains(response.statusCode);
      if (!isRedirect || location == null) return response;
      if (redirects == 5) {
        throw const KaraokeApiException('Django redirected too many times.');
      }

      currentUri = currentUri.resolve(location);
      if (response.statusCode == 303 ||
          ((response.statusCode == 301 || response.statusCode == 302) &&
              currentMethod == 'POST')) {
        currentMethod = 'GET';
        currentBody = null;
        currentHeaders.remove('Content-Type');
        currentHeaders.remove('X-CSRFToken');
        currentHeaders.remove('Referer');
      }
    }
    throw const KaraokeApiException('Could not complete Django request.');
  }

  void _storeCookies(http.Response response) {
    final setCookie = response.headers.entries
        .where((entry) => entry.key.toLowerCase() == 'set-cookie')
        .map((entry) => entry.value)
        .join(',');
    final matches = RegExp(r'(?:^|,\s*)([A-Za-z0-9_-]+)=([^;,\s]+)')
        .allMatches(setCookie);
    for (final match in matches) {
      final name = match.group(1)!;
      final value = match.group(2)!;
      if (value.toLowerCase() == 'deleted') {
        _cookies.remove(name);
      } else {
        _cookies[name] = value;
      }
    }
  }

  void logout() {
    _cookies.clear();
    _csrfToken = null;
  }

  Map<String, dynamic> _decodeResponse(http.Response response) {
    if (response.statusCode < 200 || response.statusCode >= 300) {
      final text = utf8.decode(response.bodyBytes);
      final details = text.length > 240 ? '${text.substring(0, 240)}…' : text;
      throw KaraokeApiException(
        'Django request failed (HTTP ${response.statusCode})'
        '${details.isEmpty ? '.' : ': $details'}',
      );
    }
    final decoded = jsonDecode(utf8.decode(response.bodyBytes));
    if (decoded is! Map<String, dynamic>) {
      throw const KaraokeApiException('Django returned invalid JSON.');
    }
    return decoded;
  }

  void close() => _client.close();
}
