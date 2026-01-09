
import time

from flask import Flask, render_template, request, jsonify
from bakong_khqr import KHQR
import requests
import qrcode
import ssl
import urllib3
import io
import base64

# Disable SSL warnings for testing
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)

khqr_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJkYXRhIjp7ImlkIjoiMDM5ODE3Zjg1ZmI2NGNlYSJ9LCJpYXQiOjE3Njc5NDgyMTgsImV4cCI6MTc3NTcyNDIxOH0.0pjNqkwZzg9v8G-tXHPx-qGuJtFibQM9uO5xkoTRmeo"
khqr = KHQR(khqr_token)
khqr.token = khqr_token


@app.get('/')
def home():  # put application's code here
    return render_template('index.html')


@app.post('/check-payment')
def check_payment():  # put application's code here
    json_data = request.get_json()
    md5 = json_data.get('md5')
    res = requests.post(
        'https://api-bakong.nbc.gov.kh/v1/check_transaction_by_md5',
        json={
            'md5': md5
        },
        headers={
            'authorization': f'Bearer {khqr.token}',
            'Content-Type': 'application/json'
        }
    )

    return res.json()


@app.post('/checkout')
def checkout():
    # 1. Generate the KHQR data

    qr_string = khqr.create_qr(
        bank_account='nol_piseth@bkrt',
        merchant_name='Nol Piseth',
        merchant_city='Phnom Penh',
        amount=100,
        currency='KHR',
        store_label='MShop',
        phone_number='855884777905',
        bill_number='TRX' + str(int(time.time())),
        terminal_label='Cashier-01',
        static=False
    )
    md5 = khqr.generate_md5(qr_string)

    # 2. Generate the QR image in memory (Base64)
    qr_obj = qrcode.QRCode(box_size=10, border=4,version=1,error_correction=qrcode.constants.ERROR_CORRECT_L)
    qr_obj.add_data(qr_string)
    qr_obj.make(fit=True)
    img = qr_obj.make_image(fill_color="black", back_color="white")
    img.save("./static/qrcode.png")

    # 3. Pass everything to the template
    return render_template('payment.html',
                           amount=100,
                           currency='KHR',
                           md5=md5)

@app.route('/success')
def success():
    return render_template('success.html')

@app.route('/cancel')
def cancel():
    # You can log the cancellation here if needed
    return render_template('index.html')


if __name__ == '__main__':
    app.run()
