import sys
from yourname import portrait,names
for a in sys.argv[1:]:
    n=int(a)
    if n in (1,3):portrait(n)
    elif n==2:names()
    elif n<7:
        import weather
        weather.make(n)
    else:
        import door
        door.make(n)
