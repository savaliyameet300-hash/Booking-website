from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Booking

User = get_user_model()


class AuthenticationTests(TestCase):
	def test_auth_pages_render(self):
		login_response = self.client.get(reverse('booking:login'))
		signup_response = self.client.get(reverse('booking:signup'))
		self.assertContains(login_response, 'Sign in to Safar')
		self.assertContains(signup_response, 'Create your account')

	def test_signup_creates_and_authenticates_user(self):
		response = self.client.post(reverse('booking:signup'), {
			'username': 'newtraveller',
			'email': 'traveller@example.com',
			'password1': 'JourneySafe9!x',
			'password2': 'JourneySafe9!x',
		})
		self.assertRedirects(response, reverse('booking:search'))
		self.assertTrue(response.wsgi_request.user.is_authenticated)
		self.assertTrue(User.objects.get(username='newtraveller').check_password('JourneySafe9!x'))

	def test_signin_and_signout(self):
		User.objects.create_user(username='returning', password='JourneySafe9!x')
		login_response = self.client.post(reverse('booking:login'), {
			'username': 'returning',
			'password': 'JourneySafe9!x',
		})
		self.assertRedirects(login_response, reverse('booking:search'))
		self.assertTrue(login_response.wsgi_request.user.is_authenticated)

		logout_response = self.client.post(reverse('booking:logout'))
		self.assertRedirects(logout_response, reverse('booking:search'))
		self.assertFalse(logout_response.wsgi_request.user.is_authenticated)

	def test_signup_rejects_external_next_url(self):
		response = self.client.post(reverse('booking:signup'), {
			'username': 'safeuser',
			'email': 'safe@example.com',
			'password1': 'JourneySafe9!x',
			'password2': 'JourneySafe9!x',
			'next': 'https://outside.example/',
		})
		self.assertRedirects(response, reverse('booking:search'))

class SearchTests(TestCase):
	def test_search_renders_each_travel_mode(self):
		for mode, label in [('flight', 'Flights'), ('train', 'Trains'), ('bus', 'Buses')]:
			with self.subTest(mode=mode):
				response = self.client.get(reverse('booking:search'), {'mode': mode})
				self.assertEqual(response.status_code, 200)
				self.assertContains(response, f'{label} to Boston')

	def test_sorted_results_keep_original_fare_selection(self):
		response = self.client.get(reverse('booking:search'), {'mode': 'train', 'sort': 'price'})
		self.assertEqual(response.context['journeys'][0]['fare'], 39)
		self.assertEqual(response.context['journeys'][0]['index'], 1)


class BookingTests(TestCase):
	def test_selected_fare_is_saved_and_shown(self):
		departure = date.today() + timedelta(days=2)
		response = self.client.post(reverse('booking:create'), {
			'mode': 'train',
			'journey': '1',
			'origin': 'New York',
			'destination': 'Boston',
			'departure': departure.isoformat(),
			'return_date': '',
			'trip': 'oneway',
			'passengers': '2',
		})
		self.assertEqual(response.status_code, 302)
		booking = Booking.objects.get()
		self.assertEqual(booking.fare, 39)
		self.assertEqual(booking.total, 78)
		self.assertEqual(booking.session_key, self.client.session.session_key)
		confirmation = self.client.get(response.url)
		self.assertContains(confirmation, 'Your next trip is taking shape.')

	def test_booking_is_not_visible_to_another_session(self):
		departure = date.today() + timedelta(days=2)
		response = self.client.post(reverse('booking:create'), {
			'mode': 'bus',
			'journey': '0',
			'origin': 'New York',
			'destination': 'Boston',
			'departure': departure.isoformat(),
			'trip': 'oneway',
			'passengers': '1',
		})
		other_client = self.client_class()
		self.assertEqual(other_client.get(response.url).status_code, 404)
		self.assertNotContains(other_client.get(reverse('booking:list')), 'New York')
