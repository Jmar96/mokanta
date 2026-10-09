from django.contrib.auth import get_user_model
from django.conf import settings
from django.utils import timezone
from django.test import TestCase
from django.test import override_settings
from django.urls import reverse
from datetime import timedelta
from pathlib import Path
import tempfile
from mokanta_app.database import get_reserved_songs, remove_all_reserved
from mokanta_app.models import PlayerPageLock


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
		self.assertContains(response, "acquirePlayerPageLock()")
		self.assertContains(response, 'class="player-checking"')
		self.assertContains(response, 'id="player-lock-checking"')
		self.assertContains(response, "createPlayerLockToken()")
		self.assertNotContains(response, "crypto.randomUUID()")

	def test_demo_player_route_renders_lock_check(self):
		response = self.client.get(reverse("demo_player"))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'id="player-lock-checking"')
		self.assertContains(response, "acquirePlayerPageLock()")

	def test_songs_page_loads_reserved_queue(self):
		response = self.client.get(reverse("karaoke_songs"))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'class="main_content"')
		self.assertContains(response, 'id="reserved_songs"')
		self.assertContains(response, 'fetch("/api/reserved/")')
		self.assertContains(response, 'aria-current="page">Songs</a>')


class PlayerPageLockTests(TestCase):
	def test_only_one_page_token_can_acquire_the_lock(self):
		first_token = "01234567-89ab-cdef-0123-456789abcdef"
		second_token = "11234567-89ab-cdef-0123-456789abcdef"

		first_response = self.client.post(
			reverse("acquire_player_lock"),
			{"token": first_token},
		)
		second_response = self.client.post(
			reverse("acquire_player_lock"),
			{"token": second_token},
		)

		self.assertEqual(first_response.status_code, 200)
		self.assertTrue(first_response.json()["available"])
		self.assertEqual(second_response.status_code, 409)
		self.assertFalse(second_response.json()["available"])

	def test_owner_can_heartbeat_and_release_the_lock(self):
		token = "01234567-89ab-cdef-0123-456789abcdef"
		self.client.post(reverse("acquire_player_lock"), {"token": token})

		heartbeat = self.client.post(reverse("heartbeat_player_lock"), {"token": token})
		release = self.client.post(reverse("release_player_lock"), {"token": token})

		self.assertEqual(heartbeat.status_code, 200)
		self.assertTrue(heartbeat.json()["active"])
		self.assertTrue(release.json()["released"])
		self.assertFalse(PlayerPageLock.objects.exists())

	def test_another_page_cannot_release_the_active_lock(self):
		owner_token = "01234567-89ab-cdef-0123-456789abcdef"
		other_token = "11234567-89ab-cdef-0123-456789abcdef"
		self.client.post(reverse("acquire_player_lock"), {"token": owner_token})

		response = self.client.post(reverse("release_player_lock"), {"token": other_token})

		self.assertFalse(response.json()["released"])
		self.assertEqual(str(PlayerPageLock.objects.get(pk=1).token), owner_token)

	def test_expired_player_lock_can_be_acquired_by_another_page(self):
		first_token = "01234567-89ab-cdef-0123-456789abcdef"
		second_token = "11234567-89ab-cdef-0123-456789abcdef"
		PlayerPageLock.objects.create(
			pk=1,
			token=first_token,
			heartbeat_at=timezone.now() - timedelta(seconds=21),
		)

		response = self.client.post(reverse("acquire_player_lock"), {"token": second_token})

		self.assertEqual(response.status_code, 200)
		self.assertTrue(response.json()["available"])
		self.assertEqual(str(PlayerPageLock.objects.get(pk=1).token), second_token)

	def test_unavailable_page_explains_player_is_in_use(self):
		response = self.client.get(reverse("player_unavailable"))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, "Player is currently in use")
		self.assertContains(response, "another tab or on another device")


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
