import 'package:flutter/material.dart';

import '../models/queue_entry.dart';
import '../models/song.dart';

class CatalogTab extends StatefulWidget {
  const CatalogTab({
    super.key,
    required this.songs,
    required this.queue,
    required this.userName,
    required this.loading,
    required this.error,
    required this.busy,
    required this.onReserve,
    required this.onPlay,
  });

  final List<Song> songs;
  final List<QueueEntry> queue;
  final String userName;
  final bool loading;
  final String? error;
  final bool busy;
  final Future<void> Function(Song song) onReserve;
  final ValueChanged<Song> onPlay;

  @override
  State<CatalogTab> createState() => _CatalogTabState();
}

class _CatalogTabState extends State<CatalogTab> {
  final _searchController = TextEditingController();
  String _query = '';

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final normalizedQuery = _query.trim().toLowerCase();
    final filtered = widget.songs
        .where((song) {
          return song.title.toLowerCase().contains(normalizedQuery);
        })
        .toList(growable: false);

    if (widget.loading) {
      return const Center(child: CircularProgressIndicator());
    }
    if (widget.error != null) {
      return _ErrorPanel(
        title: 'Could not load the local song catalog',
        details: widget.error!,
      );
    }

    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'Hi, ${widget.userName}! Ready to sing?',
                style: Theme.of(context).textTheme.titleLarge
                    ?.copyWith(fontWeight: FontWeight.w700),
              ),
              const SizedBox(height: 12),
              TextField(
                controller: _searchController,
                decoration: InputDecoration(
                  labelText: 'Search songs',
                  prefixIcon: const Icon(Icons.search),
                  suffixIcon: _query.isEmpty
                      ? null
                      : IconButton(
                          tooltip: 'Clear search',
                          onPressed: () {
                            _searchController.clear();
                            setState(() => _query = '');
                          },
                          icon: const Icon(Icons.close),
                        ),
                  border: const OutlineInputBorder(),
                ),
                onChanged: (value) => setState(() => _query = value),
              ),
            ],
          ),
        ),
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 6),
          child: Row(
            children: [
              Text(
                '${filtered.length} songs',
                style: Theme.of(context).textTheme.labelLarge,
              ),
              const Spacer(),
              const Icon(Icons.queue_music, size: 18),
              const SizedBox(width: 6),
              Text('${widget.queue.length} reserved'),
            ],
          ),
        ),
        Expanded(
          child: filtered.isEmpty
              ? const Center(child: Text('No songs match your search.'))
              : ListView.separated(
                  padding: const EdgeInsets.fromLTRB(12, 4, 12, 16),
                  itemCount: filtered.length,
                  separatorBuilder: (context, index) =>
                      const SizedBox(height: 5),
                  itemBuilder: (context, index) {
                    final song = filtered[index];
                    final isReserved = widget.queue.any(
                      (entry) => entry.filename == song.filename,
                    );
                    return Card(
                      child: ListTile(
                        leading: CircleAvatar(
                          backgroundColor: Theme.of(context)
                              .colorScheme
                              .primaryContainer,
                          child: Text(song.number),
                        ),
                        title: Text(song.title),
                        subtitle: Text(song.filename),
                        trailing: Wrap(
                          spacing: 0,
                          children: [
                            IconButton(
                              tooltip: 'Play now',
                              onPressed: widget.busy
                                  ? null
                                  : () => widget.onPlay(song),
                              icon: const Icon(Icons.play_arrow),
                            ),
                            IconButton(
                              tooltip: isReserved ? 'Reserved' : 'Reserve song',
                              onPressed: widget.busy || isReserved
                                  ? null
                                  : () => widget.onReserve(song),
                              icon: Icon(
                                isReserved
                                    ? Icons.check_circle
                                    : Icons.add_circle_outline,
                              ),
                            ),
                          ],
                        ),
                      ),
                    );
                  },
                ),
        ),
      ],
    );
  }
}

class _ErrorPanel extends StatelessWidget {
  const _ErrorPanel({required this.title, required this.details});

  final String title;
  final String details;

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(Icons.error_outline, size: 40),
            const SizedBox(height: 12),
            Text(title, textAlign: TextAlign.center),
            const SizedBox(height: 8),
            SelectableText(details, textAlign: TextAlign.center),
          ],
        ),
      ),
    );
  }
}
