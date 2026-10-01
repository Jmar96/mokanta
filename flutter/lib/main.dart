import 'package:audioplayers/audioplayers.dart';
import 'package:flutter/material.dart';

import 'models/lyric_line.dart';
import 'models/queue_entry.dart';
import 'models/song.dart';
import 'services/karaoke_api.dart';
import 'widgets/catalog_tab.dart';
import 'widgets/login_tab.dart';
import 'widgets/player_tab.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const MokantaApp());
}

class MokantaApp extends StatelessWidget {
  const MokantaApp({super.key, this.api, this.audioPlayer});

  final KaraokeApi? api;
  final AudioPlayer? audioPlayer;

  @override
  Widget build(BuildContext context) {
    const ink = Color(0xFF201A17);
    const cream = Color(0xFFF5EFE3);
    return MaterialApp(
      title: 'Mokanta',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(
          seedColor: const Color(0xFFB77B3C),
          surface: cream,
        ),
        scaffoldBackgroundColor: cream,
        appBarTheme: const AppBarTheme(
          backgroundColor: ink,
          foregroundColor: cream,
          centerTitle: false,
        ),
        useMaterial3: true,
      ),
      home: _MokantaHome(
        api: api ?? KaraokeApi(),
        audioPlayer: audioPlayer ?? AudioPlayer(),
      ),
    );
  }
}

class _MokantaHome extends StatefulWidget {
  const _MokantaHome({required this.api, required this.audioPlayer});

  final KaraokeApi api;
  final AudioPlayer audioPlayer;

  @override
  State<_MokantaHome> createState() => _MokantaHomeState();
}

class _MokantaHomeState extends State<_MokantaHome> {
  List<Song> _songs = const [];
  List<QueueEntry> _queue = const [];
  List<LyricLine> _lyrics = const [];
  Duration _position = Duration.zero;
  String _userName = '';
  String? _catalogError;
  String? _queueError;
  String? _nowPlaying;
  String _status = 'Ready';
  bool _catalogLoading = true;
  bool _queueLoading = false;
  bool _busy = false;
  bool _queueMode = false;
  bool _signedIn = false;
  int _selectedTab = 0;

  @override
  void initState() {
    super.initState();
    widget.audioPlayer.onPositionChanged.listen((position) {
      if (mounted) setState(() => _position = position);
    });
    widget.audioPlayer.onPlayerComplete.listen((_) {
      if (_queueMode) _advanceQueue();
    });
  }

  Future<void> _signIn(String username, String password) async {
    setState(() {
      _busy = true;
      _catalogLoading = true;
      _catalogError = null;
    });
    try {
      await widget.api.login(username, password);
      await _loadAccount(username);
    } catch (error) {
      if (!mounted) return;
      setState(() {
        _catalogError = error.toString();
        _catalogLoading = false;
      });
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _signUp({
    required String username,
    required String email,
    required String password,
    required String passwordConfirmation,
  }) async {
    setState(() {
      _busy = true;
      _catalogLoading = true;
      _catalogError = null;
    });
    try {
      await widget.api.register(
        username: username,
        email: email,
        password: password,
        passwordConfirmation: passwordConfirmation,
      );
      await _loadAccount(username);
    } catch (error) {
      if (!mounted) return;
      setState(() {
        _catalogError = error.toString();
        _catalogLoading = false;
      });
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _loadAccount(String username) async {
    final songs = await widget.api.fetchCatalog();
    final queue = await widget.api.fetchQueue();
    if (!mounted) return;
    setState(() {
      _songs = songs;
      _queue = queue;
      _userName = username.trim();
      _signedIn = true;
      _catalogLoading = false;
      _queueError = null;
    });
  }

  void _signOut() {
    widget.api.logout();
    setState(() {
      _signedIn = false;
      _songs = const [];
      _queue = const [];
      _lyrics = const [];
      _nowPlaying = null;
      _queueMode = false;
      _catalogError = null;
      _catalogLoading = true;
      _selectedTab = 0;
      _status = 'Ready';
    });
    widget.audioPlayer.stop();
  }

  Future<void> _refreshQueue() async {
    if (mounted) {
      setState(() {
        _queueLoading = true;
        _queueError = null;
      });
    }
    try {
      final queue = await widget.api.fetchQueue();
      if (!mounted) return;
      setState(() {
        _queue = queue;
        _queueLoading = false;
      });
    } catch (error) {
      if (!mounted) return;
      setState(() {
        _queueError = error.toString();
        _queueLoading = false;
      });
    }
  }

  Future<void> _reserve(Song song) async {
    setState(() => _busy = true);
    try {
      await widget.api.reserveSong(song, _userName);
      await _refreshQueue();
      if (mounted) _showMessage('${song.title} added to the queue.');
    } catch (error) {
      if (mounted) _showMessage('Could not reserve song: $error');
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _playSong(Song song) async {
    setState(() {
      _selectedTab = 1;
      _queueMode = false;
      _busy = true;
      _status = 'Loading ${song.title}...';
    });
    try {
      await _loadAndPlay(song.filename);
      if (mounted) setState(() => _status = 'Playing ${song.title}');
    } catch (error) {
      if (mounted) {
        setState(() => _status = 'Playback failed');
        _showMessage('Could not play ${song.title}: $error');
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _loadAndPlay(String filename) async {
    final playback = await widget.api.playSong(filename);
    await widget.audioPlayer.stop();
    await widget.audioPlayer.play(UrlSource(playback.audioUri.toString()));
    if (!mounted) return;
    setState(() {
      _nowPlaying = filename.replaceFirst(
        RegExp(r'\.(mid|kar)$', caseSensitive: false),
        '',
      );
      _lyrics = playback.lyrics;
      _position = Duration.zero;
    });
  }

  Future<void> _startQueue() async {
    if (_busy) return;
    setState(() {
      _busy = true;
      _queueMode = true;
      _status = 'Loading queue...';
    });
    try {
      final queue = await widget.api.fetchQueue();
      if (mounted) setState(() => _queue = queue);
      if (queue.isEmpty) {
        if (mounted) {
          setState(() {
            _queueMode = false;
            _status = 'No reserved songs.';
          });
        }
      } else {
        await _playQueueFrom(queue);
      }
    } catch (error) {
      if (mounted) {
        setState(() => _status = 'Queue playback failed');
        _showMessage('Could not start the queue: $error');
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _playQueueFrom(List<QueueEntry> queue) async {
    var nextQueue = queue;
    while (nextQueue.isNotEmpty) {
      final current = nextQueue.first;
      try {
        await _loadAndPlay(current.filename);
        if (mounted) {
          setState(() {
            _queueMode = true;
            _status = 'Playing reserved songs';
          });
        }
        return;
      } catch (error) {
        if (mounted) {
          setState(() {
            _queueMode = true;
            _nowPlaying = null;
            _lyrics = const [];
            _status =
                'Could not play ${current.title}. The song is still queued; '
                'tap Next to skip it.';
          });
          _showMessage(
            'Could not play ${current.title}. It was left in the queue.\n$error',
          );
        }
        return;
      }
    }
    if (mounted) {
      setState(() {
        _queue = const [];
        _queueMode = false;
        _nowPlaying = null;
        _lyrics = const [];
        _status = 'No more reserved songs.';
      });
    }
  }

  Future<void> _advanceQueue() async {
    if (_busy || !_queueMode) return;
    setState(() {
      _busy = true;
      _status = 'Loading next song...';
    });
    try {
      final remaining = await widget.api.finishSong();
      if (mounted) setState(() => _queue = remaining);
      await _playQueueFrom(remaining);
    } catch (error) {
      if (mounted) {
        setState(() => _status = 'Could not advance queue');
        _showMessage('Could not advance the queue: $error');
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _togglePause() async {
    if (widget.audioPlayer.state == PlayerState.playing) {
      await widget.audioPlayer.pause();
      if (mounted) setState(() => _status = 'Paused');
    } else if (_nowPlaying != null) {
      await widget.audioPlayer.resume();
      if (mounted) setState(() => _status = 'Playing $_nowPlaying');
    }
  }

  void _showMessage(String message) {
    ScaffoldMessenger.of(context)
      ..hideCurrentSnackBar()
      ..showSnackBar(SnackBar(content: Text(message)));
  }

  @override
  void dispose() {
    widget.audioPlayer.dispose();
    widget.api.close();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('MOKANTA'),
        actions: [
          if (_signedIn)
            IconButton(
              tooltip: 'Sign out',
              onPressed: _signOut,
              icon: const Icon(Icons.logout),
            ),
        ],
      ),
      body: _signedIn
          ? IndexedStack(
              index: _selectedTab,
              children: [
                CatalogTab(
                  songs: _songs,
                  queue: _queue,
                  userName: _userName,
                  loading: _catalogLoading,
                  error: _catalogError,
                  busy: _busy,
                  onReserve: _reserve,
                  onPlay: _playSong,
                ),
                PlayerTab(
                  queue: _queue,
                  lyrics: _lyrics,
                  position: _position,
                  nowPlaying: _nowPlaying,
                  status: _status,
                  queueError: _queueError,
                  queueLoading: _queueLoading,
                  playing: widget.audioPlayer.state == PlayerState.playing,
                  busy: _busy,
                  canAdvance: _queueMode,
                  onStart: _startQueue,
                  onPause: _togglePause,
                  onNext: _advanceQueue,
                  onRefresh: _refreshQueue,
                ),
              ],
            )
          : LoginTab(
              loading: _busy,
              error: _catalogError,
              onSignIn: _signIn,
              onSignUp: _signUp,
            ),
      bottomNavigationBar: _signedIn
          ? NavigationBar(
              selectedIndex: _selectedTab,
              onDestinationSelected: (index) =>
                  setState(() => _selectedTab = index),
              destinations: const [
                NavigationDestination(
                  icon: Icon(Icons.library_music_outlined),
                  selectedIcon: Icon(Icons.library_music),
                  label: 'Songs',
                ),
                NavigationDestination(
                  icon: Icon(Icons.mic_none),
                  selectedIcon: Icon(Icons.mic),
                  label: 'Karaoke',
                ),
              ],
            )
          : null,
    );
  }
}
