from django.db import models
from django.conf import settings

# Create your models here.
# model will replicate a calendar (CRUD) that allows user to view their upcoming/past events

class SchedulePlanner(models.Model):
    #  user going, go, or cancel an event
    STATUS = [
        ('PLANNED', 'Planned'),
        ('ATTENDED', 'Attended'),
        ('CANCELLED', 'Cancelled'),
    ]

    # will be login page, each calendar should be personal to each user, not public
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='schedule_events')

    # description of event for user
    event_name = models.CharField(max_length=200)
    event_date= models.DateField()
    event_time= models.TimeField()
    venue_name = models.CharField(max_length=200)
    venue_city = models.CharField(max_length=100)

    # new characteristic for calendar. allow users to add in a remainder/note, e.g "bring a poncho! rain expect :(" etc.
    notes = models.TextField(blank=True)

    # new characteristic for calendar. allow users to view status of event
    status_of_event = models.CharField(choices=STATUS, max_length=10, default='PLANNED')

    # object representation
    def __str__(self):
        return self.event_name
