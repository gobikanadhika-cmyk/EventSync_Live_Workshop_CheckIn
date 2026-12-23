document.addEventListener("DOMContentLoaded", function () {

    console.log("EventSync Dashboard Loaded Successfully!");

    function updateDashboard() {

        fetch("/api/dashboard")
            .then(response => response.json())
            .then(data => {

                document.getElementById("totalEvents").textContent = data.total_events;

                document.getElementById("totalParticipants").textContent = data.total_participants;

                document.getElementById("checkedIn").textContent = data.checked_in;

                document.getElementById("availableSeats").textContent = data.available_seats;

            })
            .catch(error => {
                console.error("Dashboard Error:", error);
            });
    }

    updateDashboard();

    setInterval(updateDashboard, 5000);

});