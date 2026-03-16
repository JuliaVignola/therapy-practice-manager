let selectedDate = null;
let sessionID = null;

// CREATE SESSION
document.getElementById("formCreateSession").addEventListener("submit", function(e){
  e.preventDefault();
  let patient_id = document.getElementById("patient_id").value;
  let horary = document.getElementById("horary").value;
  let cost = document.getElementById("cost").value;

  if(!selectedDate || !horary) {
    alert("Please select a date and time");
    return;
  }

  fetch("/calendar/create-session", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({
      patient_id: patient_id,
      date_session: selectedDate,
      horary: horary,
      cost: cost
    })
  })
  .then(r => r.json())
  .then(data => {
    if(data.status === "error") {
      alert(data.message);
      return;
    }
    closeCreateModal();
    location.reload();
  });
});

document.addEventListener("DOMContentLoaded", function () {
  let calendarEl = document.getElementById("calendar");

  let calendar = new FullCalendar.Calendar(calendarEl, {
    timeZone: 'UTC-6',
    slotMinTime: "08:00:00",
    slotMaxTime: "21:00:00",
    slotDuration: "00:10:00",
    slotLabelInterval: "01:00",
    headerToolbar: { left: "prev,next today", center: "title", right: "dayGridMonth,timeGridWeek" },
    initialView: "dayGridMonth",
    height: "auto",
    editable: true,
    eventStartEditable: true,
    eventDurationEditable: false,
    selectable: true,
    events: "/api/sessions",

    dateClick: function(info){
      selectedDate = info.dateStr.split("T")[0];
      if(info.dateStr.includes("T")){
        let hour = info.dateStr.split("T")[1].substring(0,5);
        document.getElementById("horary").value = hour;
      }
      document.getElementById("modalCreateSession").style.display = "block";
    },

    eventDrop: function(info){
      let id = info.event.id;
      let newDate = info.event.start;
      let iso = newDate.toISOString().slice(0,19);

      fetch("/sessions/reschedule", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({id: id, date_session: iso})
      })
      .then(r => r.json())
      .then(data => {
        if(data.status === "error") {
          alert(data.message);
          info.revert();
          return;
        }
        location.reload();
      });
    },

    eventClick: function(info){
      sessionID = info.event.id;
      document.getElementById("modalPatient").innerText = info.event.title;
      document.getElementById("modalState").innerText = info.event.extendedProps.state;
      document.getElementById("modalCost").innerText = info.event.extendedProps.cost;
      document.getElementById("modalSession").style.display = "block";
    }
  });

  calendar.render();
});

// MODAL FUNCTIONS
function closeCreateModal(){
  document.getElementById("formCreateSession").reset();
  document.getElementById("modalCreateSession").style.display = "none";
  selectedDate = null;
}
function closeModal(){ document.getElementById("modalSession").style.display = "none"; }
function cancelSession(){ window.location.href = "/sessions/cancel/" + sessionID; }
function completeSession(){ window.location.href = "/sessions/complete/" + sessionID; }