import uuid

from django.db import models


class Booking(models.Model):
	MODES = [
		('flight', 'Flight'),
		('train', 'Train'),
		('bus', 'Bus'),
	]

	reference = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
	session_key = models.CharField(max_length=40, db_index=True)
	mode = models.CharField(max_length=8, choices=MODES)
	origin = models.CharField(max_length=100)
	destination = models.CharField(max_length=100)
	departure_date = models.DateField()
	return_date = models.DateField(null=True, blank=True)
	passengers = models.PositiveSmallIntegerField(default=1)
	operator = models.CharField(max_length=100)
	fare = models.PositiveIntegerField()
	created_at = models.DateTimeField(auto_now_add=True)

	@property
	def total(self):
		return self.fare * self.passengers

	def __str__(self):
		return f'{self.get_mode_display()} {self.origin} to {self.destination} ({self.reference})'
