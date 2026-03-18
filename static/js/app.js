// Initialize Animations
AOS.init();

// --- 1. SPA Navigation ---
function showSection(sectionId) {
    document.querySelectorAll('.view-section').forEach(sec => sec.classList.remove('active'));
    document.getElementById(sectionId).classList.add('active');
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// --- 2. AI Symptom Checker ---
const symptomDB = {
    "fever": "General Physician", "headache": "Neurology", "chest": "Cardiology",
    "stomach": "Gastroenterology", "skin": "Dermatology", "tooth": "Dentist"
};

function analyzeSymptoms() {
    let input = document.getElementById('symptoms').value.toLowerCase();
    let result = document.getElementById('ai-result');
    let found = false;
    
    for (let key in symptomDB) {
        if (input.includes(key)) {
            result.innerHTML = `<span class="text-success">✅ We recommend visiting: <b>${symptomDB[key]}</b></span>`;
            document.getElementById('b_dept').value = symptomDB[key]; // Auto-fill booking
            loadDoctors();
            found = true; break;
        }
    }
    if (!found) result.innerHTML = `<span class="text-warning">⚠️ Please consult a General Physician for further analysis.</span>`;
}

// --- 3. Smart Appointment Booking ---
const doctors = {
    "Cardiology":["Dr. gowtham", "Dr. dhruv"],
    "Neurology": ["Dr. daniel", "Dr. ashraf"],
    "General":["Dr. praveen", "Dr. hariharan"]
};

function loadDoctors() {
    let dept = document.getElementById('b_dept').value;
    let docSelect = document.getElementById('b_doc');
    docSelect.innerHTML = "";
    (doctors[dept] ||[]).forEach(doc => {
        docSelect.innerHTML += `<option value="${doc}">${doc}</option>`;
    });
}

function bookAppointment(e) {
    e.preventDefault();
    let appt = {
        name: document.getElementById('b_name').value,
        doc: document.getElementById('b_doc').value,
        time: new Date(document.getElementById('b_time').value).toLocaleString()
    };
    let appts = JSON.parse(localStorage.getItem('appts') || '[]');
    appts.push(appt);
    localStorage.setItem('appts', JSON.stringify(appts));
    alert("✅ Appointment Confirmed!");
    renderAppointments();
}

function renderAppointments() {
    let list = document.getElementById('appt-list');
    let appts = JSON.parse(localStorage.getItem('appts') || '[]');
    list.innerHTML = appts.length === 0 ? "<li class='list-group-item'>No appointments yet.</li>" : "";
    appts.forEach(a => {
        list.innerHTML += `<li class='list-group-item border-start border-success border-4 shadow-sm mb-2'>
            <strong>${a.doc}</strong> <br> <small class="text-muted"><i class="far fa-clock"></i> ${a.time}</small>
        </li>`;
    });
}

// --- 4. Blockchain Health Dashboard & Chart.js ---
let healthChartInstance = null;

async function fetchHealthData() {
    let pid = document.getElementById('d_pid').value;
    if(!pid) return alert("Enter Patient ID");
    
    let badge = document.getElementById('integrity-badge');
    badge.innerHTML = `<i class="fas fa-spinner fa-spin"></i> Fetching from Blockchain...`;
    
    try {
        let res = await fetch(`/api/health_record/${pid}`);
        let data = await res.json();
        
        if(data.error) { 
            badge.innerHTML = `<span class="badge bg-danger">Record Not Found</span>`; 
            return; 
        }
        
        // Update UI Badge
        if(data.integrity === "Valid") {
            badge.innerHTML = `<span class="badge bg-success px-3 py-2 fs-6"><i class="fas fa-shield-check"></i> Blockchain Verified Data</span><br><small class="text-muted text-truncate d-block mt-1" style="max-width:200px">Hash: ${data.hash}</small>`;
        } else {
            badge.innerHTML = `<span class="badge bg-danger px-3 py-2 fs-6"><i class="fas fa-exclamation-triangle"></i> Data Tampering Detected!</span>`;
        }

        // SAFELY Extract Analysis Data (Prevents crashes if data is missing)
        let analysis = data.analysis || {};
        let bloodPressure = analysis.blood_pressure || "120/80 (Default)";
        let condition = analysis.condition || "Unknown";
        
        // If the database doesn't have an array of heart rates, use this fallback array
        let heartRates = analysis.heart_rates ||[70, 72, 75, 73, 71];

        // Update Text Details
        document.getElementById('patient-details').classList.remove('d-none');
        document.getElementById('p_name').innerText = data.name || "Unknown Patient";
        document.getElementById('p_bp').innerText = bloodPressure;
        document.getElementById('p_cond').innerText = condition;

        // Render Chart.js with the safe data
        renderChart(heartRates);

    } catch (e) {
        console.error(e);
        badge.innerHTML = `<span class="badge bg-danger">Server Error</span>`;
    }
}
function renderChart(heartRates) {
    const ctx = document.getElementById('healthChart').getContext('2d');
    if(healthChartInstance) healthChartInstance.destroy();
    
    healthChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels:['Jan', 'Feb', 'Mar', 'Apr', 'May'],
            datasets:[{
                label: 'Heart Rate (bpm)',
                data: heartRates,
                borderColor: '#0d6efd',
                backgroundColor: 'rgba(13, 110, 253, 0.1)',
                borderWidth: 3, fill: true, tension: 0.4
            }]
        },
        options: { responsive: true, plugins: { legend: { display: false } } }
    });
}

// --- 5. Emergency Locator ---
function locateEmergency() {
    let status = document.getElementById('geo-status');
    status.innerHTML = `<i class="fas fa-spinner fa-spin text-danger"></i> Locating you via GPS...`;
    
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition((position) => {
            let lat = position.coords.latitude;
            let lon = position.coords.longitude;
            status.innerHTML = `<span class="text-success">Location found! Redirecting to Maps...</span>`;
            setTimeout(() => {
                window.open(`https://www.google.com/maps/search/Hospitals+near+me/@${lat},${lon},14z`, '_blank');
                status.innerHTML = "";
            }, 1000);
        }, () => {
            status.innerHTML = `<span class="text-danger">Location access denied. Please call 911 / 108 directly!</span>`;
        });
    } else {
        status.innerHTML = "Geolocation is not supported by this browser.";
    }
}

// Init
window.onload = () => { loadDoctors(); renderAppointments(); };