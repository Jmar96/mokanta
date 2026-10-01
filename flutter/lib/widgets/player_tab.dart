import 'package:flutter/material.dart';

import '../models/lyric_line.dart';
import '../models/queue_entry.dart';

class PlayerTab extends StatelessWidget {
  const PlayerTab({
    super.key,
    required this.queue,
    required this.lyrics,
    required this.position,
    required this.nowPlaying,
    required this.status,
    required this.queueError,
    required this.queueLoading,
    required this.playing,
    required this.busy,
    required this.canAdvance,
    required this.onStart,
    required this.onPause,
    required this.onNext,
    required this.onRefresh,
  });

  final List<QueueEntry> queue;
  final List<LyricLine> lyrics;
  final Duration position;
  final String? nowPlaying;
  final String status;
  final String? queueError;
  final bool queueLoading;
  final bool playing;
  final bool busy;
  final bool canAdvance;
  final VoidCallback onStart;
  final VoidCallback onPause;
  final VoidCallback onNext;
  final VoidCallback onRefresh;

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Expanded(
          flex: 3,
          child: Container(
            width: double.infinity,
            margin: const EdgeInsets.all(14),
            padding: const EdgeInsets.all(22),
            decoration: BoxDecoration(
              color: const Color(0xFF201A17),
              borderRadius: BorderRadius.circular(20),
            ),
            child: Column(
              children: [
                Text(
                  nowPlaying ?? 'Ready to sing?',
                  textAlign: TextAlign.center,
                  style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    color: const Color(0xFFF5EFE3),
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 12),
                Expanded(
                  child: LyricsView(
                    lines: lyrics,
                    positionMs: position.inMilliseconds,
                  ),
                ),
                Text(
                  status,
                  style: Theme.of(context).textTheme.labelLarge
                      ?.copyWith(color: const Color(0xFFD8C7AD)),
                ),
              ],
            ),
          ),
        ),
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 12),
          child: Wrap(
            alignment: WrapAlignment.center,
            spacing: 10,
            runSpacing: 8,
            children: [
              FilledButton.icon(
                onPressed: busy ? null : onStart,
                icon: const Icon(Icons.queue_music),
                label: const Text('Play queue'),
              ),
              OutlinedButton.icon(
                onPressed: nowPlaying == null ? null : onPause,
                icon: Icon(playing ? Icons.pause : Icons.play_arrow),
                label: Text(playing ? 'Pause' : 'Resume'),
              ),
              OutlinedButton.icon(
                onPressed: busy || !canAdvance ? null : onNext,
                icon: const Icon(Icons.skip_next),
                label: const Text('Next'),
              ),
            ],
          ),
        ),
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 14, 16, 6),
          child: Row(
            children: [
              Text(
                'Reserved queue',
                style: Theme.of(context).textTheme.titleMedium,
              ),
              const Spacer(),
              IconButton(
                onPressed: queueLoading ? null : onRefresh,
                tooltip: 'Refresh reserved queue',
                icon: const Icon(Icons.refresh),
              ),
            ],
          ),
        ),
        if (queueError != null)
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 18),
            child: Text(
              'Queue unavailable: $queueError',
              style: TextStyle(color: Theme.of(context).colorScheme.error),
            ),
          ),
        Expanded(
          flex: 2,
          child: queueLoading && queue.isEmpty
              ? const Center(child: CircularProgressIndicator())
              : queue.isEmpty
              ? const Center(child: Text('No songs are reserved yet.'))
              : ListView.builder(
                  itemCount: queue.length,
                  itemBuilder: (context, index) {
                    final entry = queue[index];
                    return ListTile(
                      dense: true,
                      leading: CircleAvatar(
                        radius: 16,
                        child: Text('${index + 1}'),
                      ),
                      title: Text(entry.title),
                      subtitle: Text('Reserved by ${entry.user}'),
                      trailing: index == 0 && nowPlaying != null
                          ? const Icon(Icons.graphic_eq)
                          : null,
                    );
                  },
                ),
        ),
      ],
    );
  }
}

class LyricsView extends StatefulWidget {
  const LyricsView({super.key, required this.lines, required this.positionMs});

  final List<LyricLine> lines;
  final int positionMs;

  @override
  State<LyricsView> createState() => _LyricsViewState();
}

class _LyricsViewState extends State<LyricsView> {
  final _scrollController = ScrollController();
  final Map<int, GlobalKey> _lineKeys = {};
  int? _requestedScrollIndex;

  @override
  void didUpdateWidget(covariant LyricsView oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (!identical(oldWidget.lines, widget.lines)) {
      _lineKeys.clear();
      _requestedScrollIndex = null;
      if (_scrollController.hasClients) {
        _scrollController.jumpTo(0);
      }
    }
  }

  @override
  void dispose() {
    _scrollController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final lines = widget.lines;
    if (lines.isEmpty) {
      return const Center(
        child: Text(
          'Lyrics will appear here',
          style: TextStyle(color: Color(0xFF9A8E80)),
        ),
      );
    }

    var activeIndex = 0;
    for (var index = 1; index < lines.length; index++) {
      if (lines[index].startMs > widget.positionMs) break;
      activeIndex = index;
    }
    _scrollToActiveLine(activeIndex);

    return SingleChildScrollView(
      key: const ValueKey('lyrics-scroll'),
      controller: _scrollController,
      padding: const EdgeInsets.symmetric(vertical: 10),
      child: Column(
        children: [
          for (var index = 0; index < lines.length; index++)
            Padding(
              key: _keyForLine(index),
              padding: const EdgeInsets.symmetric(vertical: 5),
              child: _buildLine(
                lines[index],
                index == activeIndex,
                widget.positionMs,
              ),
            ),
        ],
      ),
    );
  }

  GlobalKey _keyForLine(int index) =>
      _lineKeys.putIfAbsent(index, GlobalKey.new);

  void _scrollToActiveLine(int index) {
    if (_requestedScrollIndex == index) return;
    _requestedScrollIndex = index;
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted || _requestedScrollIndex != index) return;
      final context = _lineKeys[index]?.currentContext;
      if (context == null ||
          !_scrollController.hasClients ||
          _scrollController.position.viewportDimension <= 0) {
        _requestedScrollIndex = null;
        return;
      }
      Scrollable.ensureVisible(
        context,
        alignment: 0.38,
        duration: const Duration(milliseconds: 350),
        curve: Curves.easeInOut,
      );
    });
  }

  Widget _buildLine(LyricLine line, bool active, int positionMs) {
    return Text.rich(
      TextSpan(
        children: line.syllables.map((syllable) {
          final elapsed = positionMs >= syllable.endMs;
          final current =
              positionMs >= syllable.timeMs && positionMs < syllable.endMs;
          return TextSpan(
            text: syllable.text,
            style: TextStyle(
              color: elapsed || current
                  ? const Color(0xFFF4B66D)
                  : active
                  ? const Color(0xFFF5EFE3)
                  : const Color(0xFF9A8E80),
              fontSize: active ? 23 : 17,
              fontWeight: current
                  ? FontWeight.w700
                  : elapsed
                  ? FontWeight.w500
                  : FontWeight.normal,
            ),
          );
        }).toList(),
      ),
      textAlign: TextAlign.center,
      maxLines: 2,
      overflow: TextOverflow.ellipsis,
    );
  }
}
