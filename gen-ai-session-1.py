## installed python, vs code
## create a virtual environment 
# python -m venv venv
## create github account 
## install required packages


## syntax basic python
## python data structures - list, tuple, dictionary, set


my_list = [111,45454,23423,234234,23424323,'string',12121,111,111,111] ## mutable data types
my_list = set(my_list)  ## converting list to set to remove duplicates
# print(my_list)
# type(my_list)
# print(type(my_list), "this is becoming set now")
my_tuple = ("NAME",True,False,1.1) ## immutable
my_dict = {"name":"Kriti","is_student":True,"height":1.1} # mutable data type
my_set = {1232,2,3,4,5,6,7,8,9,9,8} # set is mutable , not ordered
# print(type(my_dict))
# my_set[0]
# print(my_set[0])
# # 1,2,3,4,5
# # "name"
# # True, False - bool
# # 1.1 float number

# # print(my_list, "before modification")
# # print(my_tuple)


# # my_list.append(6)
# # print(my_list, "after modification")
# # my_list.remove(3)
# # print(my_list, "after modification")

# #print(my_list[1], "second element of list")
# # my_list[0] = 1000
# # print(my_list, "after modification")

# # my_list.append("Ravi")
# # print(my_list, "after modification")
# # my_list.insert(3, "Added at index 3")
# # print(my_list, "after modification")

# # my_list.reverse()
# # print(my_list, "after modification")

# print(my_set)


my_dict_1 = {"name":"Kriti","is_student":True,"height":5.1}

print(my_dict_1["height"])  ## accessing value using key
my_dict_1["height"] = 5.5  ## modifying value using key
print(my_dict_1)

print(my_dict_1.keys())  ## getting all keys
print(my_dict_1.values())  ## getting all values
print(my_dict_1.items())  ## getting all key value pairs


#my_tuple.index("NAME")  ## getting index of an element in tuple

my_tuple = ("NAME",True,False,1.1, 2323,2323,2221,2323) ## immutable

print(my_tuple)  ## counting occurrences of an element in tuple

# my_tuple[0] = "NEW NAME"  ## trying to modify tuple will give error
# print(my_tuple)

my_tuple.count(2323)  ## counting occurrences of an element in tuple
print(my_tuple.count(2323))


# conditional statements - if, elif, else
# loops - for, while
# functions - def, return, parameters
# classes - class, __init__, self, methods

# start using Gen AI - install openai package