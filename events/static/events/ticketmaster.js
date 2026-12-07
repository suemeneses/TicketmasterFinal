

// js for dark and light modes
document.addEventListener('DOMContentLoaded', function(){

    const darkModeButton = document.getElementById('darkModeButton');
    const themeIcon = document.getElementById('themeIcon');

    // keeping user preferences saved even after refresh
    let themePreference = localStorage.getItem('theme');
    if (!themePreference) {
        themePreference = 'light';
    }
    // apply saved theme
    document.documentElement.setAttribute('data-bs-theme', themePreference);
    // update icon
    themeIcon.className = themePreference === 'light' ? 'bi bi-moon-fill' : 'bi bi-sun-fill';
    // when button is clicked
    darkModeButton.addEventListener('click', function(){
        let newTheme = document.documentElement.getAttribute('data-bs-theme') === 'light' ? 'dark' : 'light';

        document.documentElement.setAttribute('data-bs-theme', newTheme);
        localStorage.setItem('theme', newTheme);

        themeIcon.className = newTheme === 'light' ? 'bi bi-moon-fill' : 'bi bi-sun-fill';
    });
});
    // FullC initialize
    document.addEventListener('DOMContentLoaded', function(){
    const calendarEl = document.getElementById('calendar');
    if(calendarEl){
        const savedEvent = JSON.parse(document.getElementById('saved-events').textContent);
        const calendarEvents = savedEvent.map(function(event){
            return {
                id: event.id,
                title: event.event_name,
                start: event.event_date + 'T' + event.event_time,

                extendedProps: {
                    venue_name: event.venue_name,
                    venue_city: event.venue_city,
                    status_of_event: event.status_of_event,
                    notes: event.notes
                }
            }
        })

        const calendar = new FullCalendar.Calendar(calendarEl, {
            initialView: 'dayGridMonth',
            // navigation of calendar and viewing options
            headerToolbar: {
                left: 'prev,next today',
                center: 'title',
                right: 'dayGridMonth,timeGridWeek,timeGridDay,listWeek'
            },
            events: calendarEvents,

            // when clicked
            eventClick: function(info) {
                const event = info.event;
                // Id for db
                document.getElementById('modalEventId').value=event.id;

                // Display event information in the modal
                document.getElementById('modalEventName').textContent = event.title;

                //delete or keep
                document.getElementById('deleteEventButton').onclick = function(){
                    return confirm('Are you sure you want to delete "' + event.title + '"?')
                }

                document.getElementById('modalEventDate').textContent =
                    event.start.toLocaleDateString();

                document.getElementById('modalEventTime').textContent =
                    event.start.toLocaleTimeString();

                document.getElementById('modalVenueName').textContent =
                    event.extendedProps.venue_name;

                document.getElementById('modalVenueCity').textContent =
                    event.extendedProps.venue_city;

                // Display the current status and notes
                 document.getElementById('modalEventStatus').value =
                    event.extendedProps.status_of_event;

                document.getElementById('modalEventNotes').value =
                    event.extendedProps.notes;

                // Open the Bootstrap modal
                const modalElement = document.getElementById('editEventModal');
                const editModal = bootstrap.Modal.getOrCreateInstance(modalElement);

                 editModal.show();
            }
        });

        calendar.render();
    }
});