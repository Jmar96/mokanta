import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:mokanta_flutter/models/song.dart';
import 'package:mokanta_flutter/services/karaoke_api.dart';

void main() {
  group('KaraokeApi', () {
    test(
      'signs in with Django and carries session cookies to catalog',
      () async {
        final requests = <http.Request>[];
        final api = KaraokeApi(
          baseUri: Uri.parse('http://mokanta.test'),
          client: MockClient((request) async {
            requests.add(request);
            if (request.url.path == '/mokanta_app/login/' &&
                request.method == 'GET') {
              return http.Response(
                '<form><input name="csrfmiddlewaretoken" value="csrf-value"></form>',
                200,
                headers: {'set-cookie': 'csrftoken=csrf-cookie; Path=/'},
              );
            }
            if (request.url.path == '/mokanta_app/login/' &&
                request.method == 'POST') {
              expect(request.headers['X-CSRFToken'], 'csrf-value');
              expect(request.headers['Cookie'], 'csrftoken=csrf-cookie');
              expect(request.body, contains('username=jamie'));
              expect(request.body, contains('password=secret'));
              return http.Response(
                '',
                302,
                headers: {
                  'location': '/mokanta_app/songlist/',
                  'set-cookie': 'sessionid=logged-in-session; Path=/',
                },
              );
            }
            if (request.url.path == '/mokanta_app/songlist/') {
              expect(
                request.headers['Cookie'],
                'csrftoken=csrf-cookie; sessionid=logged-in-session',
              );
              return http.Response(
                '<form><input name="csrfmiddlewaretoken" value="rotated-token"></form>'
                '<p class="result_info">Page 1 of 1 (0 songs found)</p>',
                200,
              );
            }
            expect(request.url.path, '/api/finish_song/');
            expect(request.headers['X-CSRFToken'], 'rotated-token');
            return http.Response(jsonEncode({'queue': []}), 200);
          }),
        );

        await api.login('jamie', 'secret');
        expect(await api.finishSong(), isEmpty);

        expect(requests.map((request) => request.method), [
          'GET',
          'POST',
          'GET',
          'POST',
        ]);
        api.close();
      },
    );

    test('registers a Django user then signs in', () async {
      final requests = <http.Request>[];
      final api = KaraokeApi(
        baseUri: Uri.parse('http://mokanta.test'),
        client: MockClient((request) async {
          requests.add(request);
          if (request.url.path == '/mokanta_app/register/' &&
              request.method == 'GET') {
            return http.Response(
              '<form><input name="csrfmiddlewaretoken" value="register-token"></form>',
              200,
              headers: {'set-cookie': 'csrftoken=csrf-cookie; Path=/'},
            );
          }
          if (request.url.path == '/mokanta_app/register/' &&
              request.method == 'POST') {
            expect(request.headers['X-CSRFToken'], 'register-token');
            expect(request.body, contains('username=newuser'));
            expect(request.body, contains('email=new%40example.test'));
            expect(request.body, contains('password1='));
            expect(request.body, contains('password2='));
            return http.Response(
              '',
              302,
              headers: {'location': '/mokanta_app/login/'},
            );
          }
          if (request.url.path == '/mokanta_app/login/' &&
              request.method == 'GET') {
            return http.Response(
              '<div class="msg-success">Account created! You can now log in.</div>'
              '<form><input name="csrfmiddlewaretoken" value="login-token"></form>',
              200,
            );
          }
          if (request.url.path == '/mokanta_app/login/' &&
              request.method == 'POST') {
            expect(request.headers['X-CSRFToken'], 'login-token');
            expect(request.body, contains('username=newuser'));
            return http.Response(
              '',
              302,
              headers: {
                'location': '/mokanta_app/songlist/',
                'set-cookie': 'sessionid=registered-session; Path=/',
              },
            );
          }
          expect(request.url.path, '/mokanta_app/songlist/');
          expect(request.headers['Cookie'], contains('registered-session'));
          return http.Response(
            '<form><input name="csrfmiddlewaretoken" value="rotated-token"></form>'
            '<p class="result_info">Page 1 of 1 (0 songs found)</p>',
            200,
          );
        }),
      );

      await api.register(
        username: 'newuser',
        email: 'new@example.test',
        password: 'password123',
        passwordConfirmation: 'password123',
      );

      expect(
        requests.map((request) => '${request.method} ${request.url.path}'),
        [
          'GET /mokanta_app/register/',
          'POST /mokanta_app/register/',
          'GET /mokanta_app/login/',
          'POST /mokanta_app/login/',
          'GET /mokanta_app/songlist/',
        ],
      );
      api.close();
    });

    test('does not submit registration when passwords do not match', () async {
      final api = KaraokeApi(
        baseUri: Uri.parse('http://mokanta.test'),
        client: MockClient((request) async {
          throw StateError('No request should be sent');
        }),
      );

      await expectLater(
        api.register(
          username: 'newuser',
          email: 'new@example.test',
          password: 'password123',
          passwordConfirmation: 'different',
        ),
        throwsA(isA<KaraokeApiException>()),
      );
      api.close();
    });

    test('reports invalid Django credentials', () async {
      final api = KaraokeApi(
        baseUri: Uri.parse('http://mokanta.test'),
        client: MockClient((request) async {
          if (request.method == 'GET') {
            return http.Response(
              '<input name="csrfmiddlewaretoken" value="csrf-value">',
              200,
              headers: {'set-cookie': 'csrftoken=csrf-cookie; Path=/'},
            );
          }
          return http.Response(
            '<form><input name="password"><ul class="errorlist">'
            '<li>Please enter a correct username and password.</li></ul></form>',
            200,
          );
        }),
      );

      expect(
        () => api.login('jamie', 'wrong'),
        throwsA(isA<KaraokeApiException>()),
      );
      api.close();
    });

    test('loads the catalog from Django song-list HTML', () async {
      final api = KaraokeApi(
        baseUri: Uri.parse('http://mokanta.test'),
        client: MockClient((request) async {
          expect(request.url.path, '/mokanta_app/songlist/');
          return http.Response('''
            <table><tbody>
              <tr><td>00019</td><td>Artist - That's It</td><td>
                <button onclick="reserveSong('00019','Artist - That\\u0027s It.kar','Guest')">Reserve</button>
              </td></tr>
            </tbody></table>
            <p class="result_info">Page 1 of 1 (1 song found)</p>
            ''', 200);
        }),
      );

      final catalog = await api.fetchCatalog();

      expect(catalog, hasLength(1));
      expect(catalog.single.number, '00019');
      expect(catalog.single.filename, "Artist - That's It.kar");
      api.close();
    });

    test('loads every Django song-list page', () async {
      final requestedPages = <String>[];
      final api = KaraokeApi(
        baseUri: Uri.parse('http://mokanta.test'),
        client: MockClient((request) async {
          requestedPages.add(request.url.queryParameters['page']!);
          final page = int.parse(request.url.queryParameters['page']!);
          final start = ((page - 1) * 50) + 1;
          final rows = List.generate(page == 1 ? 50 : 1, (index) {
            final number = start + index;
            return "<tr><td>$number</td><td>Song $number</td><td>"
                "<button onclick=\"reserveSong('$number','Song $number.mid','Guest')\">"
                'Reserve</button></td></tr>';
          }).join();
          return http.Response(
            '<table><tbody>$rows</tbody></table>'
            '<p class="result_info">Page $page of 2 (51 songs found)</p>',
            200,
          );
        }),
      );

      final catalog = await api.fetchCatalog();

      expect(requestedPages, ['1', '2']);
      expect(catalog, hasLength(51));
      expect(catalog.last.filename, 'Song 51.mid');
      api.close();
    });

    test(
      'parses queue responses and encodes filenames when reserving',
      () async {
        final requests = <http.Request>[];
        final api = KaraokeApi(
          baseUri: Uri.parse('http://mokanta.test'),
          client: MockClient((request) async {
            requests.add(request);
            if (request.url.path == '/api/reserved/') {
              return http.Response(
                jsonEncode({
                  'queue': [
                    {
                      'number': '00012',
                      'filename': 'Cueshe - Stay 1.kar',
                      'user': 'Jamie',
                    },
                  ],
                }),
                200,
              );
            }
            return http.Response(
              jsonEncode({'status': 'success', 'message': '00003 reserved'}),
              200,
            );
          }),
        );

        final queue = await api.fetchQueue();
        await api.reserveSong(
          const Song(number: '00003', filename: 'Artist - Song Name.kar'),
          'Jamie Doe',
        );

        expect(queue, hasLength(1));
        expect(queue.single.title, 'Cueshe - Stay 1');
        expect(
          requests.last.url.pathSegments[requests.last.url.pathSegments.length -
              2],
          'Jamie Doe',
        );
        expect(requests.last.url.pathSegments[3], 'Artist - Song Name.kar');
        api.close();
      },
    );

    test('gets the CSRF token and sends it when finishing a song', () async {
      final api = KaraokeApi(
        baseUri: Uri.parse('http://mokanta.test'),
        client: MockClient((request) async {
          if (request.url.path == '/mokanta_app/login/') {
            return http.Response(
              '<input type="hidden" name="csrfmiddlewaretoken" value="form-token">',
              200,
              headers: {'set-cookie': 'csrftoken=cookie-token; Path=/'},
            );
          }
          expect(request.method, 'POST');
          expect(request.headers['X-CSRFToken'], 'form-token');
          expect(request.headers['Cookie'], 'csrftoken=cookie-token');
          return http.Response(jsonEncode({'queue': []}), 200);
        }),
      );

      expect(await api.finishSong(), isEmpty);
      api.close();
    });

    test('resolves audio URLs and parses timed lyric syllables', () async {
      final api = KaraokeApi(
        baseUri: Uri.parse('http://mokanta.test'),
        client: MockClient((request) async {
          expect(request.url.path, '/api/play/Artist%20-%20Song.kar/');
          return http.Response(
            jsonEncode({
              'audio': '/media/output.wav',
              'lyrics': [
                {'time': 0, 'text': '/Hel'},
                {'time': 500, 'text': 'lo'},
                {'time': 1000, 'text': ' world'},
              ],
            }),
            200,
          );
        }),
      );

      final playback = await api.playSong('Artist - Song.kar');
      expect(
        playback.audioUri,
        Uri.parse('http://mokanta.test/media/output.wav'),
      );
      expect(playback.lyrics, hasLength(1));
      expect(playback.lyrics.single.syllables.map((item) => item.text), [
        'Hel',
        'lo',
        ' world',
      ]);
      expect(playback.lyrics.single.syllables.first.endMs, 500);
      api.close();
    });
  });
}
