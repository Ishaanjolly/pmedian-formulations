
""" 
To download the data from the OR-library. Please run this script in your command prompt.

Courtesy: John Beasley

"""
import requests
import os

fixed_path = "http://people.brunel.ac.uk/~mastjjb/jeb/orlib/files/" 
urls = []
for i in range(1,41): 
    urls.append(fixed_path + "pmed" + f"{i}"+ ".txt")
    
if not os.path.isdir("./Data"):
   os.makedirs("./Data")

for i,j in zip(urls, range(1,41)): 
    url_res = requests.get(url= i)
    with open("./Data/pmed" + f"{j}" + ".txt", "wb") as file: 
        file.write(url_res.content)
