import math
print("Hello, World!")
print("*" * 10)

print("Hello, World!")
2+3

x = 1
y = 2
unit_price = 3


students_count = 1000
rating = 4.99
is_published = False
course_name = "Python Programming"
print(students_count, rating, is_published, course_name)

message = """
Hi John,
This is Mosh from codewithmosh.com
Blah blah blah
"""

print(len(message))
print(course_name[0])
print(course_name[-1])
print(course_name[0:3])
print(course_name[0:])
print(course_name[:3])
print(course_name[:])

course = "Python \"Programming"
print(course)


first = "Tejaswi Guru Sai"
last = "Gogineni"
full = f"{first} {last}"
print(full)

full_sample = f"{len(first)} {2+2}"
print(full_sample)

print(course_name.upper())
print(course_name.lower())
print(course_name.title())
print(course_name.strip())
print(course_name.find("Pro"))
print(course_name.replace("Python", "Java"))
print("Pro" in course_name)
print("swift" not in course_name)


x = 1
x = 1.1
x = 1 + 2j  # a + Bi

print(10+3)
print(10-3)
print(10*3)
print(10/3)
print(10//3)
print(10 % 3)
print(10**3)


x = 10
x = x + 3
x += 3

print(round(2.9))
print(round(-2.9))
print(abs(-2.9))
print(math.ceil(2.2))
print(math.floor(2.9))


a = input("a: ")
b = int(a) + 1
print(f"a: {a}, b: {b}")

# int(a)
# float(a)
# bool(a)
# str(a)


print(10 > 3)
print(10 >= 3)
print(10 < 20)
print(10 <= 20)
print(10 == 10)
print(10 == "10")
print(10 != 10)
print("bag" > "apple")
print("bag" == "BAG")
print(ord("b"))
print(ord("B"))


temperature = 45
if temperature > 30:
    print("It's warm")
    print("Drink plenty of water")
elif temperature > 20:
    print("It's a nice day")
else:
    print("It's cold")
print("Done")

age = 22
if age >= 18:
    print("Eligible")
else:
    print("Not eligible")

# message = "Eligible" if age >= 18 else "Not eligible"
print(message)


high_income = False
good_credit = True
student = False

# if student:
# print("Eligible")
# else:
# print("Not eligible")

if high_income and good_credit:
    print("Eligible")
else:
    print("Not eligible")

if (high_income or good_credit) and not student:
    print("Eligible")
else:
    print("Not eligible")


# CHaining comparison operators
age = 22
if 18 <= age < 65:
    print("Eligible")


for number in range(3):
    print("Attempt", number + 1, (number + 1) * ".")
for number in range(1, 4):
    print("Attempt", number, number * ".")
for number in range(1, 10, 2):
    print("Attempt", number, number * ".")


successful = False
for number in range(3):
    print("Attempt")
    if successful:
        print("Successful")
        break
else:
    print("Attempted 3 times and failed")

for x in range(5):
    for y in range(3):
        print(f"({x}, {y})")

type(5)
print(type(range(5)))
# Range is a Iterable, not a list. We can convert it to a list if we want to.
for x in "Python":
    print(x)

for x in [1, 2, 3, 4, 5]:
    print(x)

# for item in shopping_cart:
    # print(item)

number = 100
while number > 0:
    print(number)
    number //= 2


command = ""
while command.lower() != "quit":
    command = input(">")
    print("ECHO", command)


while True:
    command = input(">")
    print("ECHO", command)
    if command.lower() == "quit":
        break


count = 0
for number in range(1, 10):
    if number % 2 == 0:
        count += 1
    print(number)
print(f"We have {count} even numbers")


def greet_user(first_name, last_name):
    print(f"Hi there {first_name} {last_name}!")
    print("Welcome aboard")


greet_user("Tejaswi", "Gogineni")
greet_user("Mosh", "Hamedani")


def get_greeting(first_name, last_name):
    return f"Hi there {first_name} {last_name}!"


message = get_greeting("Tejaswi", "Gogineni")
print(message)
file = open("acontext.txt", "w")
file.write("Message")

[2, 3, 4, 5]


def multiply(*numbers):
    total = 1
    for number in numbers:
        total *= number
    return total


print(multiply(2, 3, 4, 5))
