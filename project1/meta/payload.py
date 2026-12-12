import smtplib
from email.message import EmailMessage


msg = EmailMessage()
msg["Subject"] = "Urgent, new docs."
msg["From"] ="test@dsjohaybdfuo"
msg["To"] = "root@ssle"
msg.set_content("Hello!\n Attached goes the docs u asked, pls open them")
msg.add_attachment(open("software.tar.gz", "rb").read(), maintype="application", subtype="gzip",filename="software.tar.gz")

s = smtplib.SMTP("10.255.255.58", 25)
s.send_message(msg)
s.quit()
