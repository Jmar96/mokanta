from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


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

	def test_songs_page_loads_reserved_queue(self):
		response = self.client.get(reverse("karaoke_songs"))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, 'class="main_content"')
		self.assertContains(response, 'id="reserved_songs"')
		self.assertContains(response, 'fetch("/api/reserved/")')
		self.assertContains(response, 'aria-current="page">Songs</a>')
