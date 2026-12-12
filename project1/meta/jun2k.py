import smtplib 
from email.message import EmailMessage 

for i in range(100):
    msg = EmailMessage() 
    msg['From'] = 'tdasdaest11@example.com' 
    msg['To'] = 'root@ssle' 
    msg['Subject'] = 'heloo' 
    msg.set_content('dhsahdas') 

    s = smtplib.SMTP('10.255.255.58', 25) 
    s.send_message(msg) 
    s.quit() 

