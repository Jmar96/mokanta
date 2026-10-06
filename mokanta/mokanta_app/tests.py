from django.contrib.auth import get_user_model
from django.conf import settings
from django.test import TestCase
from django.test import override_settings
from django.urls import reverse
from pathlib import Path
import tempfile
from mokanta_app.database import get_reserved_songs, remove_all_reserved


class KaraokePageTests(TestCase):
	@classmethod
	def setUpTestData(cls):
		cls.user = get_user_model().objects.create_user(
			username="karaoke-test",
			email="karaoke-test@example.com",
			password="test-password",
		)

	def setUp(self):
		self.client.force_login(self.user)

	def test_karaoke_player_page_renders(self):
		response = self.client.get(reverse("karaoke_player"))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'class="main_content"')
		self.assertContains(response, 'id="player"')
		self.assertContains(response, 'aria-current="page">Karaoke</a>')

	def test_player_background_videos_are_sorted_by_filename(self):
		response = self.client.get(reverse("karaoke_player"))

		expected_videos = sorted(
			(path.name for path in (Path(settings.BASE_DIR) / "mokanta_app" / "static" / "videos").glob("*.mp4")),
			key=str.casefold,
		)

		self.assertEqual(response.context["background_videos"], expected_videos)
		self.assertContains(response, 'id="background-video-playlist"')

	def test_mokanta_player_uses_sorted_background_video_playlist(self):
		response = self.client.get(reverse("mokanta_page"))

		expected_videos = sorted(
			(path.name for path in (Path(settings.BASE_DIR) / "mokanta_app" / "static" / "videos").glob("*.mp4")),
			key=str.casefold,
		)

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.context["background_videos"], expected_videos)
		self.assertContains(response, 'id="background-video-playlist"')
		self.assertContains(response, "10 * 60 * 1000")
		self.assertContains(response, 'bgVideo.addEventListener("pause", pauseBackgroundVideoTimer)')

	def test_songs_page_loads_reserved_queue(self):
		response = self.client.get(reverse("karaoke_songs"))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'class="main_content"')
		self.assertContains(response, 'id="reserved_songs"')
		self.assertContains(response, 'fetch("/api/reserved/")')
		self.assertContains(response, 'aria-current="page">Songs</a>')


class DemoSongListTests(TestCase):
	def setUp(self):
		remove_all_reserved()

	def tearDown(self):
		remove_all_reserved()

	def test_song_list_prompts_for_nickname(self):
		response = self.client.get(reverse("demo_song_list"))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'name="nickname"')
		self.assertContains(response, "Enter a nickname")
		self.assertNotContains(response, "No songs found.")

	def test_nickname_persists_in_session_and_logout_clears_it(self):
		response = self.client.post(
			reverse("demo_song_list"),
			{"nickname": "Mika"},
		)

		self.assertRedirects(response, reverse("demo_song_list"))
		self.assertEqual(self.client.session["demo_nickname"], "Mika")
		self.assertEqual(self.client.session.get_expiry_age(), 60 * 60 * 24 * 365)
		self.assertContains(self.client.get(reverse("demo_song_list")), "Logout (Mika)")

		response = self.client.post(reverse("demo_logout"))

		self.assertRedirects(response, reverse("demo_song_list"))
		self.assertNotIn("demo_nickname", self.client.session)

	def test_reservation_uses_nickname_from_session(self):
		self.client.post(reverse("demo_song_list"), {"nickname": "Mika"})

		response = self.client.post(
			reverse("demo_reserve_song", args=["00001", "sample.mid"]),
		)

		self.assertEqual(response.status_code, 200)
		self.assertEqual(
			get_reserved_songs(),
			[("00001", "sample.mid", "Mika")],
		)
		self.assertEqual(
			self.client.get(reverse("reserved_songs")).json()["queue"],
			[{"number": "00001", "filename": "sample.mid", "user": "Mika"}],
		)

	def test_reservation_requires_a_nickname(self):
		response = self.client.post(
			reverse("demo_reserve_song", args=["00001", "sample.mid"]),
		)

		self.assertEqual(response.status_code, 401)
		self.assertEqual(get_reserved_songs(), [])


class GeneratedAudioCleanupTests(TestCase):
	def setUp(self):
		self.media_dir = tempfile.TemporaryDirectory()
		self.addCleanup(self.media_dir.cleanup)
		self.media_root_override = override_settings(MEDIA_ROOT=Path(self.media_dir.name))
		self.media_root_override.enable()
		self.addCleanup(self.media_root_override.disable)

	def test_delete_generated_audio_removes_only_named_wav(self):
		filename = "boosted_20261006_142421_a1b2c3.wav"
		audio_path = Path(self.media_dir.name) / filename
		audio_path.write_bytes(b"wav data")

		response = self.client.post(
			reverse("delete_generated_audio"),
			{"filename": filename},
		)

		self.assertEqual(response.status_code, 200)
		self.assertEqual(response.json(), {"status": "deleted"})
		self.assertFalse(audio_path.exists())

	def test_delete_generated_audio_rejects_untrusted_filename(self):
		other_path = Path(self.media_dir.name) / "keep.wav"
		other_path.write_bytes(b"keep")

		response = self.client.post(
			reverse("delete_generated_audio"),
			{"filename": "../keep.wav"},
		)

		self.assertEqual(response.status_code, 400)
		self.assertTrue(other_path.exists())
