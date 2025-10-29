
class CheckDataType:
    def __init__(self,name,data,mydict, mytest):
        self.name = "Default Name"
        self.data = data
        self.test_method()
        self.mydict = {}
        self.Test = mytest
        if type(self.Test) == str:
            print("self.text is a string")
        

    def check_data_type(self,name):
        try:
            if type(self.name) == list:
                print(True)
            elif type(self.Test) == str:
                print("self.text is a string")
            elif type(name) == tuple:
                print("It's a tuple")
            elif type(name) == dict:
                print("It's a dictionary")
            else:
                print("It's something else")
        except Exception as e:
            print("An error occurred:", e)
        # finally:
        #     print("Execution completed.")
        else:
            print("Code executed successfully without errors.")
        print(name, "printing name variable")
        return name, "printing from return statement"
    
    def test_method(self, some_variable=None):
        print("This is a test method")

    def __str__(self):
        return f"CheckDataType with name: {self.name} and data: {self.data}"

    def __dir__(self):
        pass

    def __dict__(self):

        self.mydict["name"] = self.name
        self.mydict["data"] = self.data
        return self.mydict
    



myclass1 = CheckDataType("ravi", [1,2,3,4,5], {"name":"ravi","age":30}, "somestring")
print(myclass1.__dict__())
# Name = (1,2,3,4,5)

# myclass1.check_data_type(Name)

# myclass2 = CheckDataType("sa,", [1,2,3,4,5])
# var = myclass2.check_data_type([1,2,3,4,5])
# print(var)