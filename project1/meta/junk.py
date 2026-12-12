import smtplib 
from email.message import EmailMessage 

for i in range(100):
    msg = EmailMessage() 
    msg['From'] = 'test11@example.com' 
    msg['To'] = 'root@ssle' 
    msg['Subject'] = 'BUY CHEAP VIAGRA NOW FREE PILLS AND CIALIS' 
    msg.set_content('buy viagra cheap free shipping now cialis generic pills') 

    s = smtplib.SMTP('10.255.255.58', 25) 
    s.send_message(msg) 
    s.quit() 

