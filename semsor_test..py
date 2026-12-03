import RPi.GPIO as GPIO
import time

TRIG = 23
ECHO = 24

GPIO.setmode(GPIO.BCM)
GPIO.setup(TRIG, GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)

GPIO.output(TRIG, False)

def measure_distance():

    # Ensure trigger is LOW
    GPIO.output(TRIG, False)
    time.sleep(0.05)

    # Generate 10 microsecond pulse
    GPIO.output(TRIG, True)
    time.sleep(0.00001)
    GPIO.output(TRIG, False)

    # Wait for ECHO HIGH
    timeout = time.monotonic() + 0.03

    while GPIO.input(ECHO) == 0:
        if time.monotonic() > timeout:
            return None

    pulse_start = time.monotonic()

    # Wait for ECHO LOW
    timeout = time.monotonic() + 0.03

    while GPIO.input(ECHO) == 1:
        if time.monotonic() > timeout:
            return None

    pulse_end = time.monotonic()

    # Calculate distance
    duration = pulse_end - pulse_start

    distance = duration * 17150

    return round(distance, 2)


try:
    while True:

        distance = measure_distance()

        if distance is not None:
            print("Distance:", distance, "cm")
        else:
            print("No valid reading")

        time.sleep(0.1)

except KeyboardInterrupt:
    print("\nSensor stopped")

finally:
    GPIO.cleanup()
