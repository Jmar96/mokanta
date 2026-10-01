import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:mokanta_flutter/main.dart';
import 'package:mokanta_flutter/models/lyric_line.dart';
import 'package:mokanta_flutter/services/karaoke_api.dart';
import 'package:mokanta_flutter/widgets/login_tab.dart';
import 'package:mokanta_flutter/widgets/player_tab.dart';

void main() {
  testWidgets('signs in before searching songs loaded from Django', (
    tester,
  ) async {
    var reservedUsername = '';
    final api = KaraokeApi(
      baseUri: Uri.parse('http://mokanta.test'),
      client: MockClient((request) async {
        if (request.url.path == '/mokanta_app/login/' &&
            request.method == 'GET') {
          return http.Response(
            '<input name="csrfmiddlewaretoken" value="csrf-token">',
            200,
            headers: {'set-cookie': 'csrftoken=csrf-cookie; Path=/'},
          );
        }
        if (request.url.path == '/mokanta_app/login/' &&
            request.method == 'POST') {
          return http.Response(
            '',
            302,
            headers: {
              'location': '/mokanta_app/songlist/',
              'set-cookie': 'sessionid=logged-in; Path=/',
            },
          );
        }
        if (request.url.path == '/mokanta_app/songlist/') {
          return http.Response(_songListPage, 200);
        }
        if (request.url.path == '/api/reserved/') {
          return http.Response(jsonEncode({'queue': []}), 200);
        }
        if (request.url.path.startsWith('/api/reserve_song/')) {
          reservedUsername =
              request.url.pathSegments[request.url.pathSegments.length - 2];
          return http.Response(
            jsonEncode({'status': 'success', 'message': 'reserved'}),
            200,
          );
        }
        throw StateError('Unexpected request ${request.url}');
      }),
    );

    await tester.pumpWidget(MokantaApp(api: api));
    await tester.pumpAndSettle();
    expect(find.text('Sign in to Mokanta'), findsOneWidget);
    await tester.enterText(find.byType(TextFormField).at(0), 'jamie');
    await tester.enterText(find.byType(TextFormField).at(1), 'secret');
    await tester.tap(find.text('Sign in'));
    await tester.pumpAndSettle();

    expect(find.text('Abba - Gimme! Gimme! Gimme!'), findsOneWidget);
    await tester.enterText(find.byType(TextField).first, 'Cueshe');
    await tester.pumpAndSettle();
    expect(find.text('Cueshe - Stay 1'), findsOneWidget);
    expect(find.text('Abba - Gimme! Gimme! Gimme!'), findsNothing);
    expect(find.text('Hi, jamie! Ready to sing?'), findsOneWidget);
    expect(find.text('Your display name'), findsNothing);
    await tester.tap(find.byTooltip('Reserve song'));
    await tester.pumpAndSettle();
    expect(reservedUsername, 'jamie');
  });

  testWidgets('sign-up form collects email and password confirmation', (
    tester,
  ) async {
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: LoginTab(
            loading: false,
            error: null,
            onSignIn: (username, password) async {},
            onSignUp: ({
              required username,
              required email,
              required password,
              required passwordConfirmation,
            }) async {},
          ),
        ),
      ),
    );

    await tester.tap(find.text('Need an account? Sign up'));
    await tester.pumpAndSettle();

    expect(find.text('Create a Mokanta account'), findsOneWidget);
    expect(find.text('Email'), findsOneWidget);
    expect(find.text('Confirm password'), findsOneWidget);
    expect(find.text('Create account'), findsOneWidget);
  });

  testWidgets('lyrics scroll to the active line during playback', (
    tester,
  ) async {
    final lines = List.generate(
      20,
      (index) => LyricLine([
        LyricSyllable(
          timeMs: index * 1000,
          endMs: (index + 1) * 1000,
          text: 'Lyric line $index',
        ),
      ]),
      growable: false,
    );

    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: SizedBox(
            height: 180,
            child: LyricsView(lines: lines, positionMs: 0),
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();
    final scrollable = tester.state<ScrollableState>(find.byType(Scrollable));
    expect(scrollable.position.pixels, 0);

    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: SizedBox(
            height: 180,
            child: LyricsView(lines: lines, positionMs: 15000),
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();

    expect(scrollable.position.pixels, greaterThan(0));
    final activeLine = tester.getRect(find.text('Lyric line 15'));
    final viewport = tester.getRect(
      find.byKey(const ValueKey('lyrics-scroll')),
    );
    expect(activeLine.top, greaterThanOrEqualTo(viewport.top));
    expect(activeLine.bottom, lessThanOrEqualTo(viewport.bottom));
  });

  testWidgets('lyrics retry scrolling after the viewport becomes visible', (
    tester,
  ) async {
    final lines = List.generate(
      20,
      (index) => LyricLine([
        LyricSyllable(
          timeMs: index * 1000,
          endMs: (index + 1) * 1000,
          text: 'Lyric line $index',
        ),
      ]),
      growable: false,
    );
    var viewportHeight = 0.0;

    Widget buildLyrics() => MaterialApp(
      home: Scaffold(
        body: SizedBox(
          height: viewportHeight,
          child: LyricsView(lines: lines, positionMs: 15000),
        ),
      ),
    );

    await tester.pumpWidget(buildLyrics());
    await tester.pumpAndSettle();

    viewportHeight = 180;
    await tester.pumpWidget(buildLyrics());
    await tester.pumpAndSettle();

    final scrollable = tester.state<ScrollableState>(find.byType(Scrollable));
    expect(scrollable.position.pixels, greaterThan(0));
    final activeLine = tester.getRect(find.text('Lyric line 15'));
    final viewport = tester.getRect(
      find.byKey(const ValueKey('lyrics-scroll')),
    );
    expect(activeLine.top, greaterThanOrEqualTo(viewport.top));
    expect(activeLine.bottom, lessThanOrEqualTo(viewport.bottom));
  });

  testWidgets('only the current sung syllable is bold', (tester) async {
    const line = LyricLine([
      LyricSyllable(timeMs: 0, endMs: 500, text: 'one '),
      LyricSyllable(timeMs: 500, endMs: 1000, text: 'two '),
      LyricSyllable(timeMs: 1000, endMs: 1500, text: 'three'),
    ]);

    await tester.pumpWidget(
      const MaterialApp(
        home: Scaffold(
          body: SizedBox(
            height: 180,
            child: LyricsView(lines: [line], positionMs: 700),
          ),
        ),
      ),
    );
    await tester.pumpAndSettle();

    final richText = tester
        .widgetList<RichText>(find.byType(RichText))
        .firstWhere(
          (widget) =>
              (widget.text as TextSpan).toPlainText() == 'one two three',
        );
    final spans = _flattenTextSpans(richText.text as TextSpan)
        .where((span) => span.text?.trim().isNotEmpty ?? false)
        .toList();
    expect(spans, hasLength(3));
    final first = spans[0];
    final current = spans[1];
    final upcoming = spans[2];
    expect(first.style?.fontWeight, FontWeight.w500);
    expect(current.style?.fontWeight, FontWeight.w700);
    expect(upcoming.style?.fontWeight, FontWeight.normal);
  });
}

List<TextSpan> _flattenTextSpans(TextSpan span) => [
  span,
  for (final child in span.children ?? const <InlineSpan>[])
    if (child is TextSpan) ..._flattenTextSpans(child),
];

const _songListPage = '''
<div class="main">
  <table><tbody>
    <tr><td>00001</td><td>Abba - Gimme! Gimme! Gimme!</td><td>
      <button onclick="reserveSong('00001','Abba - Gimme! Gimme! Gimme!.mid','Jamie')">Reserve</button>
    </td></tr>
    <tr><td>00002</td><td>Cueshe - Stay 1</td><td>
      <button onclick="reserveSong('00002','Cueshe - Stay 1.kar','Jamie')">Reserve</button>
    </td></tr>
  </tbody></table>
  <p class="result_info">Page 1 of 1 (2 songs found)</p>
</div>
''';
