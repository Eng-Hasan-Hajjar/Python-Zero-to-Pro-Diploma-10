import os

file = open("kinda.txt")

f = open("lesson26/magd.txt", "rt")
print(file.read())
print(f.read())
f.close()  
file.close()  

f = open("lesson26/magd.txt", "rt")
#print(f.read(5))
print(f.readline())
print(f.readline())
f.close()  
print("--for loop ---")
f = open("lesson26/magd.txt", "rt")
for x in f:
  print(x)


f = open("lesson26/yasamin.txt", "a")
f.write("\nNow the file has more content!\n")
f.close()
#open and read the file after the appending:
f = open("lesson26/yasamin.txt", "r")
print(f.read())
#f.close()


f = open("lesson26/zahraa.txt", "w")
f.write("Woops! I have deleted the content!")
f.close()
#open and read the file after the overwriting:
f = open("lesson26/zahraa.txt", "r")
print(f.read())

os.remove("lesson26/myfile.txt")


if os.path.exists("demofile.txt"):
  os.remove("demofile.txt")
else:
  print("The file does not exist")
  


  
#f = open("lesson26/myfile.txt", "x")
#f.close()




if os.path.exists("demofile.txt"):
  os.remove("demofile.txt")
else:
  print("The file does not exist")

