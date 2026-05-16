var map = L.map('map').setView([10.7905, 78.7047], 14);
var serverUrl = 'http://localhost:5000';
// To this (use your computer's actual IP)
var serverUrl = 'http://192.168.84.206:5000';

// Map tiles setup
L.tileLayer('https://{s}.google.com/vt/lyrs=m&x={x}&y={y}&z={z}', {
    maxZoom: 24,
    subdomains: ['mt0', 'mt1', 'mt2', 'mt3']
}).addTo(map);

// Locations
var hospitalCoords = [10.829968, 78.699902];
var trafficCoords = [
    [10.828999, 78.699997],
    [10.829480, 78.699972]
];

// Markers
var hospitalMarker = L.marker(hospitalCoords, {
    icon: L.divIcon({ className: 'hospital-marker' })
}).addTo(map).bindPopup("Hospital");

var trafficMarkers = trafficCoords.map(coord => {
    return L.marker(coord, {
        icon: L.divIcon({ className: 'traffic-marker traffic-marker-red' })
    }).addTo(map).bindPopup("Traffic Signal");
});

var userMarker, pathLayer, accuracyCircle;
let userLocationSet = false;

// Update signal status display
function updateStatus(message) {
    document.getElementById('status').textContent = message;
}

// Control hardware signals
async function controlTrafficSignal(state) {
    try {
        const response = await fetch(`${serverUrl}/api/signal`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ state: state ? 'green' : 'red' })
        });
        const data = await response.json();
        console.log('Server response:', data);
        updateStatus(state ? 'Emergency mode: Green light activated' : 'Normal operation: Red light');
    } catch (error) {
        console.error('Error:', error);
        updateStatus('Connection error!');
    }
}

// Update path and check proximity
async function updatePath(lat, lng) {
    if (pathLayer) map.removeLayer(pathLayer);
    if (accuracyCircle) map.removeLayer(accuracyCircle);

    try {
        const response = await fetch(`https://router.project-osrm.org/route/v1/driving/${lng},${lat};${hospitalCoords[1]},${hospitalCoords[0]}?geometries=geojson`);
        const data = await response.json();
        
        pathLayer = L.geoJSON(data.routes[0].geometry, {
            style: { color: '#2196f3', weight: 5 }
        }).addTo(map);

        const nearSignal = trafficCoords.some(coord => {
            return L.latLng(coord).distanceTo([lat, lng]) <= 50;
        });

        controlTrafficSignal(nearSignal);
        trafficMarkers.forEach(marker => {
            marker.setIcon(L.divIcon({
                className: `traffic-marker traffic-marker-${nearSignal ? 'green' : 'red'}`
            }));
        });
    } catch (error) {
        console.error('Routing error:', error);
    }
}

// Location handlers
map.on('locationfound', e => {
    if (!userLocationSet) {
        map.setView(e.latlng, 14);
        userLocationSet = true;
    }
    
    if (userMarker) map.removeLayer(userMarker);
    userMarker = L.marker(e.latlng).addTo(map);
    updatePath(e.latlng.lat, e.latlng.lng);
});

map.on('locationerror', e => {
    alert('Location access required! Please enable GPS.');
    updateStatus('GPS not available');
});

// Initialize
map.locate({ watch: true, enableHighAccuracy: true });
updateStatus('System ready - Waiting for location...');