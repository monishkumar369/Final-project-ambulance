import cv2
from phase2_traffic_perception import get_traffic_state

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame, traffic = get_traffic_state(frame)

    # Display traffic values
    cv2.putText(frame, f"Vehicles: {traffic['vehicle_count']}", (20, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)

    cv2.putText(frame, f"Queue Length: {traffic['queue_length']} m", (20, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)

    cv2.putText(frame, f"Lane Occupancy: {traffic['lane_occupancy']}", (20, 90),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)

    cv2.imshow("Phase 2 - Traffic Perception", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()