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

# Store recent sensor readings
window = deque(maxlen=5)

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

    duration = pulse_end - pulse_start

    return round(duration * 17150, 2)


def moving_average(values):
    return sum(values) / len(values)


def median_filter(values):
    return median(values)


try:

    while True:

        raw = measure_distance()

        if raw is not None and 2 <= raw <= 400:

            window.append(raw)

            average = moving_average(window)
            median_value = median_filter(window)

            print("--------------------------------")
            print("Raw Reading:", raw, "cm")
            print("Moving Average:", round(average, 2))
            print("Median Filter:", round(median_value, 2))

        else:
            print("Invalid sensor reading")

        time.sleep(0.1)

except KeyboardInterrupt:
    print("Program stopped")

finally:
    GPIO.cleanup()
