import mymodule as mx
from mymodule import person1
import platform
mx.greeting("Jonathan")
a = mx.person1["age"]
print(a)
x = platform.system()
print(x)
d=dir(platform)
print(d)
print(platform.machine)
print(platform.system_alias)
