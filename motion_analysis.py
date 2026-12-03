import RPi.GPIO as GPIO
import time
from collections import deque
from statistics import median

TRIG = 23
ECHO = 24

GPIO.setmode(GPIO.BCM)
GPIO.setup(TRIG, GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)

GPIO.output(TRIG, False)

readings = deque(maxlen=5)
previous_distance = None
previous_velocity = None
previous_time = None

def measure_distance():

    GPIO.output(TRIG, False)
    time.sleep(0.0002)

    GPIO.output(TRIG, True)
    time.sleep(0.00001)
    GPIO.output(TRIG, False)

    timeout = time.monotonic() + 0.03

    while GPIO.input(ECHO) == 0:
        if time.monotonic() > timeout:
            return None

    pulse_start = time.monotonic()

    timeout = time.monotonic() + 0.03

    while GPIO.input(ECHO) == 1:
        if time.monotonic() > timeout:
            return None

    pulse_end = time.monotonic()

    return (pulse_end - pulse_start) * 17150


try:

    while True:

        current_time = time.monotonic()
        raw_distance = measure_distance()

        if raw_distance is None or not 2 <= raw_distance <= 400:
            time.sleep(0.1)
            continue

        readings.append(raw_distance)
        filtered_distance = median(readings)

        if previous_distance is not None:

            dt = current_time - previous_time

            velocity = (
                filtered_distance - previous_distance
            ) / dt

            if previous_velocity is not None:

                acceleration = (
                    velocity - previous_velocity
                ) / dt

                print("Acceleration:",
                      round(acceleration, 2), "cm/s²")

            print("Distance:",
                  round(filtered_distance, 2), "cm")

            print("Velocity:",
                  round(velocity, 2), "cm/s")

            if velocity < -2:
                print("Movement: APPROACHING")

            elif velocity > 2:
                print("Movement: MOVING AWAY")

            else:
                print("Movement: STATIONARY")

            print("---------------------------")

            previous_velocity = velocity

        previous_distance = filtered_distance
        previous_time = current_time

        time.sleep(0.1)

except KeyboardInterrupt:
    print("Motion analysis stopped")

finally:
    GPIO.cleanup()
