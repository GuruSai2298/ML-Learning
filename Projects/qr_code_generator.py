import qrcode

data = input('Enter the data to encode in the QR code: ').strip()
filename = input('Enter the filename to save the QR code (e.g., qrcode.png): ').strip() 

qr = qrcode.QRCode(box_size=10, border=5)
qr.add_data(data)
qr.make_image(fill_color="black", back_color="white").save(filename)
print(f"QR code generated and saved as {filename}")