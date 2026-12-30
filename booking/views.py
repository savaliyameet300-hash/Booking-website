from datetime import date, timedelta

from django.contrib.auth import login
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import SignUpForm
from .models import Booking


JOURNEYS = {
	'flight': [
		{'operator': 'Delta Air Lines', 'code': 'DL', 'details': 'Nonstop · Economy', 'depart': '8:10 AM', 'arrive': '9:32 AM', 'duration': '1h 22m', 'stops': 'Nonstop', 'fare': 129, 'tag': 'Best value'},
		{'operator': 'JetBlue', 'code': 'B6', 'details': 'Nonstop · Blue Basic', 'depart': '10:45 AM', 'arrive': '12:08 PM', 'duration': '1h 23m', 'stops': 'Nonstop', 'fare': 146, 'tag': ''},
		{'operator': 'United Airlines', 'code': 'UA', 'details': 'Nonstop · Economy', 'depart': '1:20 PM', 'arrive': '2:48 PM', 'duration': '1h 28m', 'stops': 'Nonstop', 'fare': 173, 'tag': ''},
	],
	'train': [
		{'operator': 'Amtrak Acela', 'code': 'AC', 'details': 'Business class · Wi-Fi', 'depart': '8:05 AM', 'arrive': '11:47 AM', 'duration': '3h 42m', 'stops': 'Direct', 'fare': 78, 'tag': 'Fastest'},
		{'operator': 'Amtrak Northeast Regional', 'code': 'NR', 'details': 'Coach · Cafe car', 'depart': '9:12 AM', 'arrive': '1:18 PM', 'duration': '4h 06m', 'stops': 'Direct', 'fare': 39, 'tag': 'Best value'},
		{'operator': 'Amtrak Northeast Regional', 'code': 'NR', 'details': 'Coach · Reserved seat', 'depart': '11:05 AM', 'arrive': '3:20 PM', 'duration': '4h 15m', 'stops': 'Direct', 'fare': 46, 'tag': ''},
	],
	'bus': [
		{'operator': 'Greyhound', 'code': 'GH', 'details': 'Standard · Wi-Fi', 'depart': '7:30 AM', 'arrive': '11:55 AM', 'duration': '4h 25m', 'stops': 'Direct', 'fare': 24, 'tag': 'Best value'},
		{'operator': 'FlixBus', 'code': 'FB', 'details': 'Standard · Power outlets', 'depart': '9:00 AM', 'arrive': '1:35 PM', 'duration': '4h 35m', 'stops': 'Direct', 'fare': 28, 'tag': ''},
		{'operator': 'OurBus', 'code': 'OB', 'details': 'Premium · Extra legroom', 'depart': '10:15 AM', 'arrive': '2:50 PM', 'duration': '4h 35m', 'stops': 'Direct', 'fare': 34, 'tag': ''},
	],
}
MODE_LABELS = {'flight': 'Flights', 'train': 'Trains', 'bus': 'Buses'}


def search(request):
	mode = request.GET.get('mode', 'flight')
	if mode not in JOURNEYS:
		mode = 'flight'

	tomorrow = date.today() + timedelta(days=1)
	origin = request.GET.get('origin', 'New York').strip()[:100] or 'New York'
	destination = request.GET.get('destination', 'Boston').strip()[:100] or 'Boston'
	departure = request.GET.get('departure', tomorrow.isoformat())
	return_date = request.GET.get('return_date', (tomorrow + timedelta(days=3)).isoformat())
	trip = request.GET.get('trip', 'round')
	if trip not in ('round', 'oneway'):
		trip = 'round'

	try:
		passengers = max(1, min(6, int(request.GET.get('passengers', '1'))))
	except ValueError:
		passengers = 1

	journeys = [dict(journey, index=index) for index, journey in enumerate(JOURNEYS[mode])]
	sort = request.GET.get('sort', 'recommended')
	if sort == 'price':
		journeys.sort(key=lambda journey: journey['fare'])
	elif sort == 'duration':
		journeys.sort(key=lambda journey: journey['duration'])

	context = {
		'mode': mode,
		'mode_labels': MODE_LABELS,
		'mode_label': MODE_LABELS[mode],
		'origin': origin,
		'destination': destination,
		'departure': departure,
		'return_date': return_date,
		'trip': trip,
		'passengers': passengers,
		'journeys': journeys,
		'sort': sort,
		'today': date.today().isoformat(),
		'popular_routes': [
			('New York', 'Boston', 'New York → Boston'),
			('London', 'Paris', 'London → Paris'),
			('San Francisco', 'Los Angeles', 'San Francisco → LA'),
		],
	}
	return render(request, 'booking/search.html', context)


def create_booking(request):
	if request.method != 'POST':
		return redirect('booking:search')

	mode = request.POST.get('mode', '')
	try:
		journey = JOURNEYS[mode][int(request.POST.get('journey', ''))]
		departure = date.fromisoformat(request.POST.get('departure', ''))
		return_date = date.fromisoformat(request.POST.get('return_date', '')) if request.POST.get('trip') == 'round' and mode != 'bus' else None
		passengers = int(request.POST.get('passengers', '1'))
	except (KeyError, IndexError, TypeError, ValueError):
		messages.error(request, 'That fare could not be selected. Please search again.')
		return redirect('booking:search')

	origin = request.POST.get('origin', '').strip()[:100]
	destination = request.POST.get('destination', '').strip()[:100]
	if not origin or not destination or origin.casefold() == destination.casefold() or not 1 <= passengers <= 6:
		messages.error(request, 'Please check your route and passenger details, then try again.')
		return redirect('booking:search')
	if departure < date.today() or (return_date and return_date < departure):
		messages.error(request, 'Please choose valid travel dates and search again.')
		return redirect('booking:search')

	if not request.session.session_key:
		request.session.create()
	booking = Booking.objects.create(
		session_key=request.session.session_key,
		mode=mode,
		origin=origin,
		destination=destination,
		departure_date=departure,
		return_date=return_date,
		passengers=passengers,
		operator=journey['operator'],
		fare=journey['fare'],
	)
	return redirect('booking:detail', reference=booking.reference)


def booking_detail(request, reference):
	booking = get_object_or_404(Booking, reference=reference, session_key=request.session.session_key)
	return render(request, 'booking/confirmation.html', {'booking': booking})


def my_bookings(request):
	bookings = Booking.objects.filter(session_key=request.session.session_key or '').order_by('-created_at')[:20]
	return render(request, 'booking/my_bookings.html', {'bookings': bookings})


def signup(request):
	if request.user.is_authenticated:
		return redirect('booking:search')

	next_url = request.POST.get('next') or request.GET.get('next', '')
	form = SignUpForm(request.POST if request.method == 'POST' else None)
	if form.is_valid():
		user = form.save()
		login(request, user)
		if url_has_allowed_host_and_scheme(
			next_url,
			allowed_hosts={request.get_host()},
			require_https=request.is_secure(),
		):
			return redirect(next_url)
		return redirect('booking:search')

	return render(request, 'booking/signup.html', {'form': form, 'next': next_url})
