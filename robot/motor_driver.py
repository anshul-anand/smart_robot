import RPi.GPIO as GPIO

class MotorDriver:
    def __init__(self, AIN1, AIN2, PWMA, BIN1, BIN2, PWMB, STBY):
        self.pins = {
            'AIN1': AIN1, 'AIN2': AIN2, 'PWMA': PWMA,
            'BIN1': BIN1, 'BIN2': BIN2, 'PWMB': PWMB, 'STBY': STBY
        }

        for pin in self.pins.values():
            GPIO.setup(pin, GPIO.OUT)
            GPIO.output(pin, GPIO.LOW)

        GPIO.output(self.pins['STBY'], GPIO.HIGH)

        self.pwms = {
            'A': GPIO.PWM(self.pins['PWMA'], 1000),
            'B': GPIO.PWM(self.pins['PWMB'], 1000)
        }
        for p in self.pwms.values():
            p.start(0)

    def move(self, direction, speed=80):
        if direction == "forward":
            self._set_direction(True)
        elif direction == "backward":
            self._set_direction(False)
        elif direction == "stop":
            self.stop()
            return

        for p in self.pwms.values():
            p.ChangeDutyCycle(speed)

    def _set_direction(self, forward=True):
        AIN1, AIN2 = self.pins['AIN1'], self.pins['AIN2']
        BIN1, BIN2 = self.pins['BIN1'], self.pins['BIN2']
        if forward:
            GPIO.output(AIN1, GPIO.HIGH); GPIO.output(AIN2, GPIO.LOW)
            GPIO.output(BIN1, GPIO.HIGH); GPIO.output(BIN2, GPIO.LOW)
        else:
            GPIO.output(AIN1, GPIO.LOW); GPIO.output(AIN2, GPIO.HIGH)
            GPIO.output(BIN1, GPIO.LOW); GPIO.output(BIN2, GPIO.HIGH)

    def stop(self):
        for p in self.pwms.values():
            p.ChangeDutyCycle(0)

    def cleanup(self):
        self.stop()
        for p in self.pwms.values():
            p.stop()
