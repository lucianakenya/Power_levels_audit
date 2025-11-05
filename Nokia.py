import paramiko
import getpass
import pandas as pd
from io import StringIO
from datetime import datetime
import time

# specify command to be executed, list of IPs and credentials
command = "show equipment ont status pon"
hosts = ['10.0.66.35', '10.0.66.36', '10.0.66.37']
username = "isadmin"
password = getpass.getpass()
client = paramiko.client.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

df_list = []

for host in hosts:
    print(f'Processing {host}')
    client.connect(host, username=username, password=password)
    connection = client.invoke_shell()
    time.sleep(3)
    connection.send(command + "\n")
    time.sleep(10)  # Increased sleep time to allow for data to populate

    output = ""
    while connection.recv_ready():
        output += connection.recv(65535).decode('latin-1')
        time.sleep(1)

    # Split output into lines and remove command echoes and prompt lines
    lines = output.splitlines()
    clean_output = [line for line in lines if command not in line and 'leg:isadmin>#' not in line]

    # Convert cleaned output to a DataFrame
    df_output = pd.read_fwf(StringIO("\n".join(clean_output)), colspecs=[(0, 8), (9, 21), (22, 35), (36, 44), (45, 53), (54, 65), (66, 77), (78, 89), (90, 101), (102, 111)], header=None)

    # Optionally, rename the columns to meaningful names
    df_output.columns = ['PON', 'ONT', 'Serial Number', 'Admin Status', 'Oper Status', 'OLT RX Level (dBm)', 'ONT-OLT Distance (km)', 'Desc1', 'Desc2', 'Hostname']

    for row in range(len(df_output)):
        df_output = df_output.rename(index={row: host})
    df_list.append(df_output)
    client.close()

time = datetime.now().strftime('%Y-%m-%d %H%M%S')
filename = f'output {time}.xlsx'
df_combined = pd.concat(df_list)
df_combined.to_excel(filename)

print(f"Output saved to {filename}")