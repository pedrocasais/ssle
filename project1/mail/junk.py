import smtplib 
from email.message import EmailMessage 
msg = EmailMessage() 
msg['From'] = 'test@example.com' 
msg['To'] = 'root@ssle' 
msg['Subject'] = 'BUY CHEAP VIAGRA NOW FREE PILLS AND CIALIS' 
msg.set_content('buy viagra cheap free shipping now cialis generic pills') 
s = smtplib.SMTP('127.0.0.1', 25) 
s.send_message(msg) 
s.quit() 

