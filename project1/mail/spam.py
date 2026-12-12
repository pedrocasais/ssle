import subprocess


for i in range(100):
    subprocess.run(
            ["mail","-s","test sub", "root@localhost"],
            input=f"test number: {i}\n",
            text=True)
