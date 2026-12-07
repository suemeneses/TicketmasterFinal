from django.shortcuts import render,redirect
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout
import requests
from django.utils import timezone
from datetime import datetime
from django.contrib import messages
from .models import SchedulePlanner
API_KEY = "IzSXrTM2xcxevJFdtZM9JGx3gJo29ADc"
def index(request):
    # if the request method is a post
    if request.method == "POST":

        # get search term and city
        genre = request.POST.get('genre', '')
        city  = request.POST.get('city', '')

        # check if either genre or city is empty

        if not genre or not city:
            messages.error(request, 'Both genre and city are required fields.')
            context = {
                'genre': genre,
                'city': city
            }
            return render(request, 'index.html', context)

        # call get_ticketmaster_event() to get data from the API
        ticketmaster_data = get_ticketmaster_events(genre, city)
        # if request to fetch data is unsuccessful or return None
        if ticketmaster_data is None or not isinstance(ticketmaster_data, dict):
            # error messeage to inform user
            messages.info(request, 'Server has encountered an issue while fetching data. Please try again later.')
            context = {
                'genre': genre,
                'city': city
            }
            return render(request, 'index.html', context)

        events = ticketmaster_data.get('_embedded', {}).get('events', [])
        # empty list to store user data
        event_list = []

            # iterate through events in event list coming from the api
        for event in events:

        # extract relevant information
            event_name = event.get('name', 'Not Available')

            # fixes with data handling from PR

            #images using get
            images = event.get('images',[]) or []
            event_image = ''
            if images:
                for image in images:
                    if image.get('url'):
                        if not event_image:
                            event_image = image
                        elif (image.get('width') or 0)*(image.get('height') or 0) > (event_image.get('width') or 0)*(event_image.get('height') or 0):
                            event_image = image
                if event_image:
                    event_image = event_image.get('url', '')

            # date and time + formatting
            # for db
            event_date_value=''
            event_time_value=''

            # getting data from
            event_data_time = event.get('dates',{}).get('start', {}).get('dateTime')
            if event_data_time:
                try:
                    data_time_object = datetime.fromisoformat(event_data_time.replace('Z', '+00:00'))
                    if timezone.is_naive(data_time_object):
                        data_time_object = timezone.make_aware(data_time_object)
                    data_time_object = timezone.localtime(data_time_object)
                    # for db
                    event_date_value = data_time_object.date().isoformat()
                    event_time_value = data_time_object.time().replace(tzinfo=None).isoformat(timespec='minutes')
                    #
                    event_date = data_time_object.strftime('%a %b %d %Y')
                    event_time = data_time_object.strftime('%I:%M %p')
                except (ValueError, TypeError, AttributeError):
                    event_date = 'Not Available'
                    event_time = 'Not Available'
            else:
                event_date = 'Not Available'
                event_time = 'Not Available'

            # venue information
            venue_list = event.get('_embedded',{}).get('venues',[]) or []
            if venue_list:
                venue = venue_list[0]
                venue_name= venue.get('name', 'Not Available')
                venue_city = venue.get('city', {}).get('name', 'Not Available')
                venue_state = venue.get('state',{}).get('stateCode','')
                venue_address = venue.get('address', {}).get('line1','Not Available')
            else:
                venue_name = 'Not Available'
                venue_city = 'Not Available'
                venue_state = ''
                venue_address = 'Not Available'

            ticket_link = event.get('url','')

            # create a new dictionary to store event details
            event_details = {
                'name': event_name,
                'image': event_image,
                'date': event_date,
                'time': event_time,
                'event_date_value': event_date_value,
                'event_time_value': event_time_value,
                'venue_name': venue_name,
                'venue_city': venue_city,
                'venue_state': venue_state,
                'venue_address': venue_address,
                'ticket_link': ticket_link
            }
            # append event details dictionary to event_list
            event_list.append(event_details)
        context = {
            'events': event_list,
            'genre': genre,
            'city': city,
            'successful_search': True
        }
        return render(request, 'index.html', context)
    # all other cases, just render page without sending/passing context to template
    return render(request,'index.html')

def get_ticketmaster_events(genre, city):
    try:
        # URL with paramters
        url = "https://app.ticketmaster.com/discovery/v2/events.json"

        # query parameters will be appended to url
        params = {
            "classificationName": genre,
            "city": city,
            "sort": 'date,asc',
            "apikey": API_KEY
        }
        # send GET request to specified URL with parameters
        response = requests.get(url, params=params, timeout=10)

        # raise exception for 4xx and 5xx status code
        response.raise_for_status()

        # parse JSON data from response

        data = response.json()

        # return parsed data
        return data
    except (requests.exceptions.RequestException, ValueError) as e:

        # handle request exceptions
        print(f"Request failed: {e}")

        # return None to indicate failure

        return None

def register_view(request):
    # if request method = post
    if request.method == 'POST':
        # create a form using the user data
        form = UserCreationForm(request.POST)

        # check whether the form is valid
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        # create an empty registration form
        form = UserCreationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data = request.POST)
        # check valid
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('index')
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})

@login_required(login_url='login')
def calendar_view(request):
    # events belonging to the signed in user
    saved_events = list(SchedulePlanner.objects.filter(user=request.user).values(
        'id',
        'event_name',
        'event_date',
        'event_time',
        'venue_name',
        'venue_city',
        'status_of_event',
        'notes'
    ))

    return render(request, 'calendar.html', {
        'saved_events': saved_events
    })


# 1.) CREATE: save the event to the database
@login_required(login_url='login')
def save_event_view(request):
    if request.method != 'POST':
        return redirect('index')
    event_name = request.POST.get('event_name')
    event_date = request.POST.get('event_date')
    event_time = request.POST.get('event_time')
    venue_name = request.POST.get('venue_name')
    venue_city = request.POST.get('venue_city')

    SchedulePlanner.objects.create(
        user=request.user,
        event_name= event_name,
        event_date=event_date,
        event_time=event_time,
        venue_name=venue_name,
        venue_city=venue_city,
    )
    messages.success(request, 'Event has been successfully added to your lineup!')

    return redirect('index')

# 3.) UPDATE: save the event to the database
@login_required(login_url='login')
def update_event_view(request):
    if request.method != 'POST':
        return redirect('calendar')
    #identify id
    event_id = request.POST.get('event_id')
    event = SchedulePlanner.objects.filter(
        id=event_id,
        user=request.user
    ).first()

    if event is None:
        messages.error(request, 'Event not found!')
        return redirect('calendar')
    event.status_of_event = request.POST.get('status_of_event')
    event.notes = request.POST.get('notes')
    event.save()
    messages.success(request, 'Event has been successfully updated!')
    return redirect('calendar')

# 4.) DELETE: save the event to the database
@login_required(login_url='login')
def delete_event_view(request):
    if request.method != 'POST':
        return redirect('calendar')

    event_id = request.POST.get('event_id')
    event = SchedulePlanner.objects.filter(
        id=event_id,
        user=request.user
    ).first()
    if event is None:
        messages.error(request, 'Event not found!')
        return redirect('calendar')
    event.delete()
    messages.success(request, 'Event has been successfully deleted!')
    return redirect('calendar')
def logout_view(request):
    logout(request)
    return redirect('index')
